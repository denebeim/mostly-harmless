"""Converge selected IPA records with the controller's existing Kerberos ticket."""

from contextlib import contextmanager
import fcntl
import http.client
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from ipapython.dn import DN


class PolicyError(Exception):
    """An operator-facing error with a message safe to log."""


def values(entry, attribute):
    return {str(value) for value in entry.get(attribute, ())}


def differs(entry, key, desired):
    current = values(entry, key)
    if isinstance(desired, (list, tuple)):
        return {str(item) for item in desired} != current
    return str(desired) not in current


@contextmanager
def apply_lock(server):
    directory = Path(tempfile.gettempdir()) / f"deepthot-ipa-{os.getuid()}"
    directory.mkdir(mode=0o700, exist_ok=True)
    stat = directory.lstat()
    if directory.is_symlink() or stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise PolicyError("Unsafe IPA controller lock directory")
    with (directory / f"{server}.lock").open("a", encoding="utf-8") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise PolicyError("An IPA policy apply is already running on this controller") from error
        yield


class Policy:
    def __init__(self, ipa, apply, allow_id_changes):
        self.ipa = ipa
        self.apply = apply
        self.allow_id_changes = allow_id_changes
        self.operation = "connect"
        self.changes = []

    def read(self, command, *args, **options):
        self.operation = command
        try:
            return self.ipa.api.Command[command](*args, all=True, **options)["result"]
        except self.ipa.errors.NotFound:
            return None

    def write(self, command, *args, **options):
        self.operation = command
        action = self.ipa.api.Command[command]
        action.ensure_finalized()
        action.args_options_2_params(*args, **options)
        self.changes.append(command)
        if self.apply:
            try:
                result = action(*args, **options)
            except self.ipa.errors.EmptyModlist:
                return
            if "completed" in result and not result["completed"]:
                raise PolicyError("IPA did not apply the requested change")

    def ensure(self, kind, args, desired=None, create=None):
        desired = desired or {}
        entry = self.read(f"{kind}_show", *args)
        if entry is None:
            self.write(f"{kind}_add", *args, **(desired | (create or {})))
            return self.read(f"{kind}_show", *args) if self.apply else {}
        drift = {
            key: value for key, value in desired.items()
            if differs(entry, key, value)
        }
        if not self.allow_id_changes and drift.keys() & {"uidnumber", "gidnumber"}:
            raise PolicyError("Existing numeric ID differs. Review before allowing renumbering.")
        if drift:
            self.write(f"{kind}_mod", *args, **drift)
        return entry

    def members(self, command, args, entry, attribute, option, desired):
        missing = sorted(set(desired) - values(entry, attribute))
        # Separate requests ensure partial success cannot hide a failed member.
        for member in missing:
            self.write(command, *args, **{option: [member]})

    def enabled(self, kind, name, entry):
        if "True" not in values(entry, "ipaenabledflag"):
            self.write(f"{kind}_enable", name)

    def automount(self, locations):
        for location, maps in locations.items():
            self.ensure("automountlocation", (location,))
            for name, keys in maps.items():
                # IPA creates the master and direct map with the location.
                self.ensure("automountmap", (location, name))
                for key, info in keys.items():
                    args = (location, name)
                    entry = self.read("automountkey_show", *args, automountkey=key)
                    if entry is None:
                        self.write("automountkey_add", *args, automountkey=key,
                                   automountinformation=info)
                    else:
                        existing = values(entry, "automountinformation")
                        if info not in existing:
                            if len(existing) != 1:
                                raise PolicyError("Existing automount key is ambiguous")
                            self.write("automountkey_mod", *args, automountkey=key,
                                       automountinformation=existing.pop(),
                                       newautomountinformation=info)

    def converge(self, profile):
        groups = profile.get("groups", {})
        for name, definition in groups.items():
            self.ensure("group", (name,), definition.get("attributes"),
                        {"nonposix": True} if definition.get("nonposix") else {})

        for name, definition in profile.get("users", {}).items():
            self.ensure("user", (name,), definition["attributes"],
                        {"noprivate": True} if definition.get("noprivate") else {})

        for name, definition in groups.items():
            entry = self.read("group_show", name) or {}
            for option in ("user", "group"):
                self.members("group_add_member", (name,), entry, f"member_{option}",
                             option, definition.get(option, []))

        for name, definition in profile.get("hbac", {}).items():
            entry = self.ensure("hbacrule", (name,), definition["attributes"])
            self.members("hbacrule_add_service", (name,), entry, "memberservice_hbacsvc",
                         "hbacsvc", definition.get("services", []))
            self.enabled("hbacrule", name, entry)

        for name, definition in profile.get("sudo", {}).items():
            for command in definition.get("commands", []):
                self.ensure("sudocmd", (command,))
            entry = self.ensure("sudorule", (name,), definition["attributes"])
            for command, attr, option, key in (
                ("add_user", "memberuser_group", "group", "groups"),
                ("add_host", "memberhost_host", "host", "hosts"),
                ("add_allow_command", "memberallowcmd_sudocmd", "sudocmd", "commands"),
            ):
                self.members(f"sudorule_{command}", (name,), entry, attr, option,
                             definition.get(key, []))
            for option in sorted(set(definition.get("options", [])) - values(entry, "ipasudoopt")):
                self.write("sudorule_add_option", name, ipasudoopt=option)
            self.enabled("sudorule", name, entry)

        for command, desired in profile.get("authentication", {}).items():
            if command not in ("pwpolicy", "krbtpolicy"):
                raise PolicyError("Unsupported authentication policy")
            entry = self.read(f"{command}_show")
            drift = {
                key: value for key, value in desired.items()
                if differs(entry, key, value)
            }
            if drift:
                self.write(f"{command}_mod", **drift)

        self.automount(profile.get("automount", {}))

        certificates = profile.get("certificates", {})
        for name in certificates.get("profiles", []):
            if self.read("certprofile_show", name) is None:
                raise PolicyError("A required built-in certificate profile is missing")
        for name, subject in certificates.get("subordinate_cas", {}).items():
            entry = self.read("ca_show", name)
            if entry is None:
                self.write("ca_add", name, ipacasubjectdn=subject)
            elif DN(subject) not in [DN(dn) for dn in values(entry, "ipacasubjectdn")]:
                raise PolicyError("Existing CA has a different subject")
        for name, definition in certificates.get("rules", {}).items():
            entry = self.ensure("caacl", (name,), definition["attributes"])
            self.members("caacl_add_profile", (name,), entry, "ipamembercertprofile_certprofile",
                         "certprofile", definition.get("profiles", []))
            self.enabled("caacl", name, entry)


def connect(ipa, profile):
    server = profile["server"]
    realm = profile["realm"]
    if not re.fullmatch(r"[a-z0-9.-]+", server) or not server.endswith("." + realm.lower()):
        raise PolicyError("IPA server must be a DNS name in the declared realm")
    ipa.api.bootstrap(
        context="cli",
        server=server,
        realm=realm,
        domain=realm.lower(),
        xmlrpc_uri=f"https://{server}/ipa/xml",
        jsonrpc_uri=f"https://{server}/ipa/json",
        tls_ca_cert=profile["ca_file"],
        fallback=False,
    )
    ipa.api.finalize()
    ipa.api.Backend.rpcclient.connect()


def main():
    policy = None
    changes = []
    stage = "Initialize IPA client"
    try:
        import ipalib

        profile = json.load(sys.stdin)
        apply = sys.argv[1] == "apply"
        allow_id_changes = sys.argv[2:] == ["allow-id-changes"]
        stage = "Connect to IPA"
        connect(ipalib, profile)
        try:
            with apply_lock(profile["server"]):
                stage = "Compare IPA policy"
                policy = Policy(ipalib, apply=False, allow_id_changes=allow_id_changes)
                changes = policy.changes
                policy.converge(profile)
                if apply and policy.changes:
                    stage = "Apply IPA policy"
                    policy = Policy(ipalib, apply=True, allow_id_changes=allow_id_changes)
                    changes = policy.changes
                    policy.converge(profile)
                    stage = "Verify IPA policy"
                    policy = Policy(ipalib, apply=False, allow_id_changes=allow_id_changes)
                    policy.converge(profile)
                    if policy.changes:
                        raise PolicyError("IPA still differs after apply")
        finally:
            ipalib.api.Backend.rpcclient.disconnect()
    except Exception as error:
        # Raw exceptions from IPA can contain private profile values.
        if isinstance(error, PolicyError):
            detail = str(error)
        elif isinstance(error, (OSError, http.client.HTTPException)):
            detail = f"Transport or local I/O failed ({type(error).__name__})"
        else:
            detail = type(error).__name__
        operation = f" ({policy.operation})" if policy else ""
        print(json.dumps({"changes": changes,
                          "error": f"{stage}{operation}: {detail}"}))
        return

    print(json.dumps({"changes": changes}))


if __name__ == "__main__":
    main()
