import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

try:
    from scripts import ipa_policy
except ModuleNotFoundError as error:
    if error.name != "ipapython":
        raise
    raise unittest.SkipTest("FreeIPA client Python packages are required") from error


CONNECTION = {
    "server": "ipa.example.test",
    "realm": "EXAMPLE.TEST",
    "ca_file": "/etc/ipa/ca.crt",
}


class MissingRecord(Exception):
    pass


class FakeDirectory:
    def __init__(self):
        self.entries = {
            ("user", (), "alice"): {
                "uid": ["alice"], "uidnumber": ["1001"], "gidnumber": ["1001"],
                "givenname": ["Alice"], "sn": ["Example"], "nsaccountlock": False,
                "mepmanagedentry": ["cn=alice"], "userpassword": [b"secret-hash"],
                "krbprincipalkey": [b"secret-key"],
            },
            ("user", (), "locked"): {"uid": ["locked"], "nsaccountlock": True},
            ("group", (), "staff"): {
                "cn": ["staff"], "gidnumber": ["1002"], "member_user": ["alice"],
                "member_group": ["ops"], "objectclass": ["posixgroup"],
            },
            ("group", (), "ops"): {"cn": ["ops"], "objectclass": ["groupofnames"]},
            ("group", (), "alice"): {"cn": ["alice"], "objectclass": ["mepManagedEntry"]},
            ("sudocmd", (), "/usr/bin/docker"): {"sudocmd": ["/usr/bin/docker"]},
            ("sudorule", (), "docker"): {
                "cn": ["docker"], "ipaenabledflag": [True], "sudoorder": ["100"],
                "memberhost_host": ["worker.example.test"], "memberuser_group": ["staff"],
                "memberallowcmd_sudocmd": ["/usr/bin/docker"], "ipasudoopt": ["!authenticate"],
            },
            ("sudorule", (), "restricted"): {
                "cn": ["restricted"], "ipaenabledflag": [True],
                "memberdenycmd_sudocmd": ["/usr/bin/su"],
            },
            ("hbacrule", (), "login"): {
                "cn": ["login"], "ipaenabledflag": [True], "usercategory": ["all"],
                "hostcategory": ["all"], "memberservice_hbacsvc": ["sshd"],
            },
            ("hbacrule", (), "disabled"): {"cn": ["disabled"], "ipaenabledflag": [False]},
            ("caacl", (), "service"): {
                "cn": ["service"], "ipaenabledflag": [True],
                "ipamembercertprofile_certprofile": ["caIPAserviceCert"],
            },
            ("certprofile", (), "caIPAserviceCert"): {"cn": ["caIPAserviceCert"]},
            ("ca", (), "ipa"): {"cn": ["ipa"]},
            ("ca", (), "services"): {
                "cn": ["services"], "ipacasubjectdn": ["CN=Services,O=EXAMPLE.TEST"],
            },
            ("pwpolicy", (), "global_policy"): {
                "cn": ["global_policy"], "krbpwdminlength": ["12"],
            },
            ("pwpolicy", (), "staff"): {"cn": ["staff"], "krbpwdminlength": ["16"]},
            ("krbtpolicy", (), "global_policy"): {"krbmaxticketlife": [86400]},
            ("automountlocation", (), "default"): {"cn": ["default"]},
            ("automountmap", ("default",), "auto.master"): {"automountmapname": ["auto.master"]},
            ("automountmap", ("default",), "auto.homes"): {"automountmapname": ["auto.homes"]},
            ("automountmap", ("default",), "auto.direct"): {"automountmapname": ["auto.direct"]},
        }
        self.add_mount("auto.master", "direct", "/-", "auto.direct")
        self.add_mount("auto.homes", "*", "*", "-fstype=nfs,rw nas.example.test:/homes/&")
        self.add_mount("auto.homes", "cifs", "cifs", "-fstype=cifs,password=inline-secret //nas/home")
        self.actor = "admin"
        self.truncated = None
        self.calls = []

    def add_mount(self, map_name, identifier, key, info):
        self.entries["automountkey", ("default", map_name), identifier] = {
            "automountkey": [key], "automountinformation": [info],
        }

    def __getitem__(self, command):
        kind, action = command.rsplit("_", 1)
        if action not in {"find", "show"}:
            raise AssertionError(f"Unexpected request for write command {command}")
        self.calls.append(command)

        def read(*args, **options):
            self.assert_read_options(options)
            if action == "find":
                assert options["sizelimit"] == 0
                assert "no_members" not in options
                if options.get("whoami"):
                    return {"result": [{"uid": [self.actor]}], "truncated": False}
                return {
                    "result": [
                        {"cn": entry["cn"]} if options.get("pkey_only") else entry
                        for (entry_kind, parents, _), entry in self.entries.items()
                        if kind == entry_kind and parents == args
                        and ("automountkey" not in options
                             or options["automountkey"] in entry["automountkey"])
                    ],
                    "truncated": self.truncated == kind,
                }
            if kind == "automountkey":
                name = options["automountkey"]
                parents = args
            elif args:
                *parents, name = args
            else:
                parents, name = (), "global_policy"
            try:
                return {"result": self.entries[kind, tuple(parents), name]}
            except KeyError as error:
                raise MissingRecord from error

        return read

    @staticmethod
    def assert_read_options(options):
        assert options["all"] is True


class PolicyExportTests(unittest.TestCase):
    def setUp(self):
        self.directory = FakeDirectory()
        self.client = SimpleNamespace(
            api=SimpleNamespace(
                Command=self.directory,
                Backend=SimpleNamespace(rpcclient=SimpleNamespace(disconnect=lambda: None)),
            ),
            errors=SimpleNamespace(NotFound=MissingRecord),
        )

    def run_cli(self, mode, profile):
        output = io.StringIO()
        diagnostics = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict(sys.modules, {"ipalib": self.client}),
            patch.object(ipa_policy, "connect") as connect,
            patch.object(sys, "stdin", io.StringIO(json.dumps(profile))),
            redirect_stdout(output), redirect_stderr(diagnostics),
        ):
            path = Path(directory) / "policy.json"
            args = ["ipa_policy.py", mode, str(path)] if mode == "export" else ["ipa_policy.py", mode]
            with patch.object(sys, "argv", args):
                status = ipa_policy.main()
            if path.exists():
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(output.getvalue(), "")
                output.write(path.read_text())
        connection = profile["ipa_policy"] if mode == "verify-export" else profile
        connect.assert_called_once_with(self.client, connection)
        return status, output.getvalue(), diagnostics.getvalue()

    def test_export_and_check_round_trip(self):
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertIsNone(status)
        profile = json.loads(output)["ipa_policy"]
        self.assertEqual(profile["users"]["alice"]["attributes"]["uidnumber"], 1001)
        self.assertEqual(profile["users"]["alice"]["attributes"]["gidnumber"], 1001)
        self.assertNotIn("alice", profile["groups"])
        self.assertEqual(profile["groups"]["staff"]["group"], ["ops"])
        self.assertEqual(profile["groups"]["staff"]["user"], ["alice"])
        self.assertEqual(profile["sudo"]["docker"]["groups"], ["staff"])
        self.assertEqual(profile["sudo"]["docker"]["options"], ["!authenticate"])
        self.assertEqual(profile["hbac"]["login"]["services"], ["sshd"])
        self.assertEqual(profile["authentication"]["pwpolicy"]["krbpwdminlength"], "12")
        self.assertEqual(profile["certificates"]["subordinate_cas"]["services"],
                         "CN=Services,O=EXAMPLE.TEST")
        self.assertEqual(profile["automount"]["default"]["auto.master"], {"/-": "auto.direct"})
        self.assertEqual(profile["automount"]["default"]["auto.homes"],
                         {"*": "-fstype=nfs,rw nas.example.test:/homes/&"})
        self.assertIn("disabled", diagnostics)
        self.assertIn("unsupported selectors", diagnostics)
        self.assertNotIn("restricted", profile["sudo"])
        self.assertNotIn("disabled", profile["hbac"])
        self.assertIn("group password policy", diagnostics)
        self.assertIn("locked", diagnostics)
        self.assertNotIn("secret", output + diagnostics)
        self.assertEqual(self.run_cli("check", profile), (None, '{"changes": []}\n', ""))

    def test_duplicate_direct_keys_are_omitted(self):
        self.directory.add_mount("auto.master", "second-direct", "/-", "auto.other-direct")
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertIsNone(status)
        profile = json.loads(output)["ipa_policy"]
        self.assertEqual(profile["automount"]["default"]["auto.master"], {})
        self.assertIn("duplicate key", diagnostics)

    def test_truncated_search_emits_no_profile(self):
        self.directory.truncated = "group"
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertEqual(status, 1)
        self.assertEqual(output, "")
        self.assertIn("group_find", diagnostics)

    def test_changed_policy_emits_no_profile(self):
        class ChangedDirectory(FakeDirectory):
            def __getitem__(self, command):
                if command == "sudorule_add_host":
                    # Check mode validates the command shape without calling it.
                    return SimpleNamespace(
                        ensure_finalized=lambda: None,
                        args_options_2_params=lambda *args, **options: {},
                    )
                read = super().__getitem__(command)

                def changed(*args, **options):
                    result = read(*args, **options)
                    if command == "sudorule_show" and args == ("docker",) and "no_members" not in options:
                        entry = self.entries["sudorule", (), "docker"]
                        entry["memberhost_host"] = ["new.example.test"]
                        result["result"] = entry
                    return result

                return changed

        self.client.api.Command = ChangedDirectory()
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertEqual(status, 1)
        self.assertFalse(output)
        self.assertIn("differs in check mode", diagnostics)

    def test_non_admin_cannot_capture(self):
        self.directory.actor = "reader"
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertEqual((status, output), (1, ""))
        self.assertIn("built-in IPA administrator", diagnostics)

    def test_posix_group_without_gid_cannot_be_exported(self):
        del self.directory.entries["group", (), "staff"]["gidnumber"]
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertEqual((status, output), (1, ""))
        self.assertIn("missing its numeric ID", diagnostics)

    def test_template_syntax_prevents_output(self):
        self.directory.add_mount("auto.homes", "unexpected", "unexpected", "{{ untrusted }}")
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertEqual((status, output), (1, ""))
        self.assertIn("contains template syntax", diagnostics)

    def test_credential_like_text_and_references_to_omitted_identities(self):
        self.directory.entries["user", (), "alice"]["homedirectory"] = "https://alice:fixture@nas.test"
        self.directory.entries["sudorule", (), "docker"]["ipasudoopt"] = ["Authorization: Bearer fixture"]
        self.directory.add_mount("auto.homes", "other", "other", "helper --password fixture")
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertIsNone(status)
        profile = json.loads(output)["ipa_policy"]
        self.assertNotIn("alice", profile["users"])
        self.assertEqual(profile["groups"]["staff"]["user"], [])
        self.assertNotIn("docker", profile["sudo"])
        self.assertNotIn("other", profile["automount"]["default"]["auto.homes"])
        self.assertNotIn("fixture", output + diagnostics)

    def test_added_membership_prevents_output(self):
        class AddedMemberDirectory(FakeDirectory):
            reads = 0

            def __getitem__(self, command):
                read = super().__getitem__(command)

                def changed(*args, **options):
                    result = read(*args, **options)
                    if command == "sudorule_show" and args == ("docker",):
                        self.reads += 1
                        if self.reads >= 2:
                            result["result"] = result["result"] | {
                                "memberhost_host": ["worker.example.test", "another.example.test"],
                            }
                    return result

                return changed

        self.client.api.Command = AddedMemberDirectory()
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertEqual((status, output), (1, ""))
        self.assertIn("changed during export", diagnostics)

    def test_later_membership_addition_fails_baseline_verification(self):
        status, captured, _ = self.run_cli("export", CONNECTION)
        self.assertIsNone(status)
        profile = json.loads(captured)
        status, result, _ = self.run_cli("verify-export", profile)
        self.assertIsNone(status)
        self.assertIn("matches the baseline", result)
        self.directory.entries["sudorule", (), "docker"]["memberhost_host"].append(
            "another.example.test"
        )
        status, result, diagnostics = self.run_cli("verify-export", profile)
        self.assertEqual((status, result), (1, ""))
        self.assertIn("differs from the baseline", diagnostics)

    def test_failed_write_leaves_no_partial_export(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "policy.json"
            with patch.object(ipa_policy, "print", create=True, side_effect=OSError):
                with self.assertRaises(OSError):
                    ipa_policy.write_export(output, "{}")
            self.assertEqual(list(Path(directory).iterdir()), [])
            ipa_policy.write_export(output, "{}")
            with self.assertRaises(FileExistsError):
                ipa_policy.write_export(output, "unexpected")
            self.assertEqual(output.read_text(), "{}\n")

    def test_existing_only_and_factor_enrollment_are_reported(self):
        entry = self.directory.entries["user", (), "alice"]
        del entry["givenname"]
        entry["ipauserauthtype"] = ["otp"]
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertIsNone(status)
        self.assertIn("existing-only", diagnostics)
        self.assertIn("factor enrollment", diagnostics)
        profile = json.loads(output)["ipa_policy"]
        del self.directory.entries["user", (), "alice"]
        _, result, _ = self.run_cli("check", profile)
        self.assertIn("Supply its required names", json.loads(result)["error"])


    def test_credential_like_identifier_fails_without_disclosing_it(self):
        location = "secret="
        self.directory.entries["automountlocation", (), location] = {"cn": [location]}
        status, output, diagnostics = self.run_cli("export", CONNECTION)
        self.assertEqual((status, output), (1, ""))
        self.assertIn("record identifier", diagnostics)
        self.assertNotIn(location, diagnostics)
