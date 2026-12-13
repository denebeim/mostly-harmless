"""Export or converge selected IPA records using the controller's Kerberos ticket."""

from contextlib import contextmanager, redirect_stderr
from io import StringIO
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
    result = entry.get(attribute)
    if result is None:
        return set()
    if not isinstance(result, (list, tuple)):
        result = (result,)
    return {str(value) for value in result}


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
            raise PolicyError("An IPA policy operation is already running on this controller") from error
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

    def find(self, kind, *args, **options):
        self.operation = f"{kind}_find"
        result = self.ipa.api.Command[self.operation](
            *args, all=True, sizelimit=0, **options
        )
        if result.get("truncated"):
            raise PolicyError("IPA search was truncated")
        return result["result"]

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
            if kind == "user" and not {"givenname", "sn"} <= desired.keys():
                raise PolicyError("An existing-only user is missing. Supply its required names before creating it.")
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
                    try:
                        entry = self.read("automountkey_show", *args, automountkey=key)
                        if entry is None and key == "/-":
                            # IPA stores direct-map keys under a key + mount-info RDN.
                            matches = self.find("automountkey", *args, automountkey=key)
                            if len(matches) > 1:
                                raise PolicyError("Existing automount key is ambiguous")
                            entry = next(iter(matches), None)
                    except self.ipa.errors.NotFound:
                        entry = None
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


USER_ATTRIBUTES = (
    "givenname", "sn", "uidnumber", "gidnumber", "homedirectory", "loginshell",
    "ipauserauthtype",
)
PASSWORD_ATTRIBUTES = (
    "krbmaxpwdlife", "krbminpwdlife", "krbpwdhistorylength", "krbpwdmindiffchars",
    "krbpwdminlength", "krbpwdmaxfailure", "krbpwdfailurecountinterval",
    "krbpwdlockoutduration", "ipapwdmaxrepeat", "ipapwdmaxsequence",
    "ipapwddictcheck", "ipapwdusercheck", "passwordgracelimit",
    "ipapwddcredit", "ipapwducredit", "ipapwdlcredit", "ipapwdocredit",
)
TICKET_ATTRIBUTES = ("krbmaxticketlife", "krbmaxrenewableage")
RULE_FIELDS = {
    "hbacrule": (
        ("accessruletype", "usercategory", "hostcategory", "servicecategory"),
        {"memberservice_hbacsvc": "services"},
    ),
    "sudorule": (
        ("usercategory", "hostcategory", "cmdcategory", "sudoorder",
         "ipasudorunasusercategory", "ipasudorunasgroupcategory"),
        {
            "memberuser_group": "groups", "memberhost_host": "hosts",
            "memberallowcmd_sudocmd": "commands", "ipasudoopt": "options",
        },
    ),
    "caacl": (
        ("ipacertprofilecategory", "usercategory", "hostcategory", "servicecategory"),
        {"ipamembercertprofile_certprofile": "profiles"},
    ),
}
CREDENTIAL_TEXT = re.compile(
    r"-----BEGIN |://[^\s/]*@|\bauthorization\s*:\s*(?:basic|bearer)\s+"
    r"|\b(?:pass(?:word|wd)?|token|secret|credentials?|api[_-]?key)\s*="
    r"|(?:^|\s)--?(?:pass(?:word|wd)?|token|secret|credentials?|api[_-]?key)\s+",
    re.IGNORECASE,
)
TEMPLATE_MARKERS = ("{{", "{%", "{#")

def single_value(entry, name):
    items = values(entry, name)
    if len(items) != 1:
        raise PolicyError("IPA record is missing a required single value")
    return next(iter(items))


def attributes(entry, allowed, multivalued=()):
    result = {}
    for name in allowed:
        items = values(entry, name)
        if items:
            if name in multivalued:
                result[name] = sorted(items)
            else:
                value = single_value(entry, name)
                result[name] = int(value) if name in {"uidnumber", "gidnumber", "sudoorder"} else value
    return result


class PolicyExport(Policy):
    def __init__(self, ipa):
        super().__init__(ipa, apply=False, allow_id_changes=False)

    def records(self, kind, key, *args, show_members=False, **options):
        if show_members:
            options["pkey_only"] = True
        entries = [(single_value(entry, key), entry)
                   for entry in self.find(kind, *args, **options)]
        for name, entry in sorted(entries, key=lambda item: item[0]):
            if CREDENTIAL_TEXT.search(name):
                raise PolicyError("IPA record identifier contains a possible inline credential")
            if show_members:
                # Some IPA API versions hide the find membership option.
                entry = self.read(f"{kind}_show", name, no_members=False)
                if entry is None:
                    raise PolicyError("IPA record disappeared during export")
            yield name, entry

    def require_admin(self):
        actor = list(self.records("user", "uid", whoami=True, pkey_only=True))
        if [name for name, _ in actor] != ["admin"]:
            raise PolicyError("Export requires the realm's built-in IPA administrator")

    def rules(self, kind, available_groups=frozenset()):
        fields, memberships = RULE_FIELDS[kind]
        result = {}
        for name, entry in self.records(kind, "cn", show_members=True):
            if "True" not in values(entry, "ipaenabledflag"):
                print(f"{kind}: omitted {name!r} (disabled or enable state unavailable)",
                      file=sys.stderr)
                continue
            # Dropping a selector or a deny member can broaden a rule on replay.
            unsupported = sorted(
                key for key in entry
                if key not in memberships and key not in fields and values(entry, key)
                and key.startswith(("member", "sourcehost", "external", "ipamember",
                                    "ipasudorunas", "ipasudoopt"))
                and not key.startswith(("memberof", "memberindirect"))
            )
            if unsupported:
                print(f"{kind}: omitted {name!r} (unsupported selectors: "
                      f"{', '.join(unsupported)})", file=sys.stderr)
                continue
            definition = {"attributes": attributes(entry, fields)}
            definition.update({target: sorted(values(entry, source))
                               for source, target in memberships.items()
                               if values(entry, source)})
            if set(definition.get("groups", [])) - available_groups:
                print(f"{kind}: omitted {name!r} (group outside exported identities)",
                      file=sys.stderr)
                continue
            command_text = definition.get("commands", []) + definition.get("options", [])
            if any(CREDENTIAL_TEXT.search(item) for item in command_text):
                print(f"{kind}: omitted {name!r} (possible inline credential)", file=sys.stderr)
                continue
            result[name] = definition
        return result

    def identities(self):
        groups = {}
        users = {}
        private_groups = set()
        for name, entry in self.records("group", "cn", show_members=True):
            classes = {value.lower() for value in values(entry, "objectclass")}
            if "mepmanagedentry" in classes:
                # IPA creates the managed group through the originating user.
                private_groups.add(name)
                continue
            if "ipaexternalgroup" in classes or values(entry, "ipaexternalmember"):
                print(f"group: omitted {name!r} (external membership)", file=sys.stderr)
                continue
            definition = {"attributes": attributes(entry, ("gidnumber",))}
            if "posixgroup" in classes:
                if "gidnumber" not in definition["attributes"]:
                    raise PolicyError("IPA POSIX group is missing its numeric ID")
            elif "gidnumber" not in definition["attributes"]:
                definition["nonposix"] = True
            for member in ("user", "group"):
                members = values(entry, f"member_{member}")
                if members:
                    definition[member] = sorted(members)
            if any(values(entry, key) for key in entry
                   if key.startswith("member_") and key not in {"member_user", "member_group"}):
                print(f"group: omitted {name!r} (unsupported member type)", file=sys.stderr)
                continue
            groups[name] = definition

        for name, entry in self.records("user", "uid"):
            if "True" in values(entry, "nsaccountlock"):
                print(f"user: omitted {name!r} (locked)", file=sys.stderr)
                continue
            desired = attributes(entry, USER_ATTRIBUTES, multivalued=("ipauserauthtype",))
            if not {"uidnumber", "gidnumber"} <= desired.keys():
                raise PolicyError("IPA user is missing numeric identity")
            if any(CREDENTIAL_TEXT.search(value) for field in desired for value in values(entry, field)):
                print(f"user: omitted {name!r} (possible inline credential)", file=sys.stderr)
                continue
            users[name] = {"attributes": desired}
            if not values(entry, "mepmanagedentry"):
                users[name]["noprivate"] = True
            if not {"givenname", "sn"} <= desired.keys():
                print(f"user: {name!r} is existing-only (required creation names are missing)",
                      file=sys.stderr)
            auth_types = set(desired.get("ipauserauthtype", []))
            if auth_types - {"password"}:
                print(f"user: review authentication for {name!r} "
                      "(factor enrollment or external authentication is outside profile coverage)",
                      file=sys.stderr)
            if any(
                values(entry, key) for key in (
                    "krbprincipalexpiration", "ipatokenradiusconfiglink",
                    "ipatokenradiususername", "ipacertmapdata", "usercertificate",
                    "ipaidpconfiglink", "altsecurityidentities", "ipapasskey",
                    *TICKET_ATTRIBUTES,
                )
            ):
                print(f"user: review {name!r} (account policy outside profile coverage)",
                      file=sys.stderr)
        available_groups = set(groups) | {
            name for name in private_groups & users.keys() if not users[name].get("noprivate")
        }
        for name, definition in groups.items():
            for kind, available in (("user", users.keys()), ("group", available_groups)):
                members = set(definition.get(kind, []))
                if members - available:
                    print(f"group: omitted {kind} memberships in {name!r} "
                          "(identity outside exported profile)", file=sys.stderr)
                    definition[kind] = sorted(members & available)
        return users, groups, available_groups

    def export_automount(self):
        locations = {}
        for location, _ in self.records("automountlocation", "cn"):
            maps = locations[location] = {}
            for name, _ in self.records("automountmap", "automountmapname", location):
                keys = maps[name] = {}
                seen = set()
                for key, entry in self.records("automountkey", "automountkey", location, name):
                    info = single_value(entry, "automountinformation")
                    if key in seen:
                        keys.pop(key, None)
                        print(f"automount: omitted a duplicate key in "
                              f"{location!r}/{name!r}", file=sys.stderr)
                    elif CREDENTIAL_TEXT.search(info) or CREDENTIAL_TEXT.search(key):
                        print(f"automount: omitted key in {location!r}/{name!r} "
                              "(possible inline credential)", file=sys.stderr)
                    else:
                        keys[key] = info
                    seen.add(key)
        return locations

    def export(self, connection):
        profile = {key: connection[key] for key in ("server", "realm", "ca_file")}
        profile["users"], profile["groups"], available_groups = self.identities()
        profile["hbac"] = self.rules("hbacrule")
        profile["sudo"] = self.rules("sudorule", available_groups)
        commands = {command for rule in profile["sudo"].values()
                    for command in rule.get("commands", [])}
        if any(name not in commands for name, _ in self.records("sudocmd", "sudocmd")):
            print("sudo: omitted commands outside exported allow lists", file=sys.stderr)
        if self.find("sudocmdgroup"):
            print("sudo: command groups are outside profile coverage", file=sys.stderr)

        profile["authentication"] = {
            kind: attributes(self.read(f"{kind}_show"), fields)
            for kind, fields in (("pwpolicy", PASSWORD_ATTRIBUTES),
                                 ("krbtpolicy", TICKET_ATTRIBUTES))
        }
        for name, _ in self.records("pwpolicy", "cn"):
            if name != "global_policy":
                print(f"authentication: omitted group password policy {name!r}", file=sys.stderr)
        profile["automount"] = self.export_automount()
        certificates = profile["certificates"] = {}
        certificates["rules"] = self.rules("caacl")
        certificates["profiles"] = [name for name, _ in self.records("certprofile", "cn")]
        if certificates["profiles"]:
            print("certificates: profile names are presence checks only; profile "
                  "definitions are outside profile coverage", file=sys.stderr)
        certificates["subordinate_cas"] = {
            name: single_value(entry, "ipacasubjectdn")
            for name, entry in self.records("ca", "cn") if name != "ipa"
        }
        return profile


def capture_policy(policy, connection):
    policy.require_admin()
    with redirect_stderr(StringIO()) as notes:
        exported = policy.export(connection)
    print(notes.getvalue(), end="", file=sys.stderr)
    policy.converge(exported)
    if policy.changes:
        raise PolicyError("Exported policy differs in check mode")
    # Convergence does not detect additions to the desired membership sets.
    with redirect_stderr(StringIO()) as current_notes:
        current = policy.export(connection)
    if current != exported or current_notes.getvalue() != notes.getvalue():
        raise PolicyError("IPA policy changed during export")

    serialized = json.dumps({"ipa_policy": exported}, indent=2, sort_keys=True)
    if any(marker in serialized for marker in TEMPLATE_MARKERS):
        raise PolicyError("IPA policy contains template syntax")
    if CREDENTIAL_TEXT.search(serialized):
        raise PolicyError("IPA policy contains a possible inline credential")
    return serialized


def write_export(path, serialized):
    destination = Path(path)
    output = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=destination.parent, delete=False,
    )
    temporary = Path(output.name)
    try:
        with output:
            print(serialized, file=output)
        # Publish only a complete file. An existing path is never replaced.
        os.link(temporary, destination)
    finally:
        temporary.unlink()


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
        mode = sys.argv[1] if len(sys.argv) > 1 else ""
        if mode not in {"apply", "check", "export", "verify-export"}:
            raise PolicyError("Expected check, apply, export, or verify-export")
        if mode == "verify-export":
            profile = profile["ipa_policy"]
        if mode == "export" and len(sys.argv) != 3:
            raise PolicyError("Export requires a new private output file path")
        apply = mode == "apply"
        allow_id_changes = sys.argv[2:] == ["allow-id-changes"]
        stage = "Connect to IPA"
        connect(ipalib, profile)
        try:
            if mode in {"export", "verify-export"}:
                stage = "Capture IPA policy"
                with apply_lock(profile["server"]):
                    policy = PolicyExport(ipalib)
                    serialized = capture_policy(policy, profile)
                if mode == "export":
                    stage = "Save private IPA policy"
                    write_export(sys.argv[2], serialized)
                else:
                    stage = "Verify exported IPA baseline"
                    if json.loads(serialized)["ipa_policy"] != profile:
                        raise PolicyError("Represented IPA policy differs from the baseline")
            else:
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
        if len(sys.argv) > 1 and sys.argv[1] in {"export", "verify-export"}:
            print(f"{stage}{operation}: {detail}", file=sys.stderr)
            return 1
        print(json.dumps({"changes": changes,
                          "error": f"{stage}{operation}: {detail}"}))
        return

    if mode == "verify-export":
        print("Represented IPA policy matches the baseline")
    elif mode != "export":
        print(json.dumps({"changes": changes}))


if __name__ == "__main__":
    sys.exit(main())
