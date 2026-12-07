"""Converge selected IPA records with the controller's existing Kerberos ticket."""

import json
import re
import sys

from ipalib import api, errors


def values(entry, attribute):
    return {str(value) for value in entry.get(attribute, ())}


class Policy:
    def __init__(self, apply, allow_id_changes):
        self.apply = apply
        self.allow_id_changes = allow_id_changes
        self.operation = "connect"
        self.changes = []

    def read(self, command, *args, **options):
        self.operation = command
        try:
            return api.Command[command](*args, all=True, **options)["result"]
        except errors.NotFound:
            return None

    def write(self, command, *args, **options):
        self.operation = command
        action = api.Command[command]
        action.ensure_finalized()
        action.args_options_2_params(*args, **options)
        self.changes.append(command)
        if self.apply:
            try:
                result = action(*args, **options)
            except errors.EmptyModlist:
                return
            if "completed" in result and not result["completed"]:
                raise RuntimeError(f"{command} did not make the requested change")

    def ensure(self, kind, args, desired=None, create=None):
        desired = desired or {}
        entry = self.read(f"{kind}_show", *args)
        if entry is None:
            self.write(f"{kind}_add", *args, **(desired | (create or {})))
            return self.read(f"{kind}_show", *args) if self.apply else {}
        drift = {
            key: value for key, value in desired.items()
            if str(value) not in values(entry, key)
        }
        if not self.allow_id_changes and drift.keys() & {"uidnumber", "gidnumber"}:
            raise ValueError("Existing numeric ID differs; review before allowing renumbering")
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
                                raise RuntimeError("Ambiguous automount key")
                            self.write("automountkey_mod", *args, automountkey=key,
                                       automountinformation=existing.pop(),
                                       newautomountinformation=info)

    def converge(self, profile):
        groups = profile.get("groups", {})
        for name, definition in groups.items():
            self.ensure("group", (name,), definition.get("attributes"),
                        {"nonposix": True} if definition.get("nonposix") else {})

        for name, definition in profile.get("users", {}).items():
            attributes = definition["attributes"]
            if self.read("user_show", name) is None and not definition.get("noprivate"):
                # IPA creates the managed private group from the requested UID.
                self.ensure("user", (name,), {
                    key: value for key, value in attributes.items() if key != "gidnumber"
                })
                if not self.apply:
                    continue
            self.ensure("user", (name,), attributes,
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
                raise ValueError("Unsupported authentication policy")
            entry = self.read(f"{command}_show")
            drift = {
                key: value for key, value in desired.items()
                if str(value) not in values(entry, key)
            }
            if drift:
                self.write(f"{command}_mod", **drift)

        self.automount(profile.get("automount", {}))

        certificates = profile.get("certificates", {})
        for name in certificates.get("profiles", []):
            if self.read("certprofile_show", name) is None:
                raise ValueError(f"Required built-in certificate profile missing: {name}")
        for name, subject in certificates.get("subordinate_cas", {}).items():
            entry = self.read("ca_show", name)
            if entry is None:
                self.write("ca_add", name, ipacasubjectdn=subject)
            elif not any(
                re.sub(r"\s+", "", dn).casefold() == re.sub(r"\s+", "", subject).casefold()
                for dn in values(entry, "ipacasubjectdn")
            ):
                raise ValueError(f"Existing CA {name} has a different subject")
        for name, definition in certificates.get("rules", {}).items():
            entry = self.ensure("caacl", (name,), definition["attributes"])
            self.members("caacl_add_profile", (name,), entry, "ipamembercertprofile_certprofile",
                         "certprofile", definition.get("profiles", []))
            self.enabled("caacl", name, entry)


def main():
    profile = json.load(sys.stdin)
    server = profile["server"]
    realm = profile["realm"]
    if not re.fullmatch(r"[a-z0-9.-]+", server) or not server.endswith("." + realm.lower()):
        raise ValueError("IPA server must be a DNS name in the declared realm")
    api.bootstrap(
        context="cli",
        server=server,
        realm=realm,
        domain=realm.lower(),
        xmlrpc_uri=f"https://{server}/ipa/xml",
        jsonrpc_uri=f"https://{server}/ipa/json",
        tls_ca_cert=profile["ca_file"],
        fallback=False,
    )
    api.finalize()
    apply = sys.argv[1] == "apply"
    allow_id_changes = sys.argv[2:] == ["allow-id-changes"]
    policy = Policy(apply=False, allow_id_changes=allow_id_changes)
    connected = False
    try:
        api.Backend.rpcclient.connect()
        connected = True
        policy.converge(profile)
        if apply and policy.changes:
            policy = Policy(apply=True, allow_id_changes=allow_id_changes)
            policy.converge(profile)
            verification = Policy(apply=False, allow_id_changes=allow_id_changes)
            verification.converge(profile)
            if verification.changes:
                raise RuntimeError("IPA still differs after apply")
        print(json.dumps({"changes": policy.changes}))
    except (errors.PublicError, ValueError, RuntimeError) as error:
        # Operation and exception class are safe to report with private profiles.
        print(json.dumps({"changes": policy.changes,
                          "error": f"{policy.operation}: {type(error).__name__}"}))
    finally:
        if connected:
            api.Backend.rpcclient.disconnect()


if __name__ == "__main__":
    main()
