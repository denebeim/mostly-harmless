"""Synthetic tests only. No directory or Docker access."""

import json
import re
import unittest
from pathlib import Path

import yaml
from ansible.plugins.filter.core import flatten
from ansible.plugins.filter.mathstuff import difference
from jinja2 import Environment, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/authentik"
DEFAULTS = yaml.safe_load((ROLE / "defaults/main.yaml").read_text())
READER = yaml.safe_load((ROOT / "ipa_authentik_reader.yaml").read_text())[0]
GROUP = "12345678-1234-1234-1234-123456789abc"
USER = "12345678-1234-1234-1234-123456789def"
ENV = Environment(undefined=StrictUndefined)
ENV.filters.update(flatten=flatten, difference=lambda a, b: difference(ENV, a, b))
ENV.filters.update(to_json=json.dumps, bool=bool, combine=lambda a, b: {**a, **b})
ENV.tests["match"] = lambda value, pattern: re.match(pattern, value) is not None


def compose(enabled, grace=0):
    settings = dict(DEFAULTS, authentik_freeipa_enabled=enabled,
                    authentik_image="ghcr.io/goauthentik/server:2026.11.1",
                    authentik_base_url="https://sso.example.invalid",
                    authentik_db_password="test-db", authentik_secret_key="test-key",
                    authentik_data_dir="/srv/example/data",
                    authentik_freeipa_password="test$only",
                    authentik_freeipa_admin_group_uuid=GROUP)
    settings["authentik_health_start_seconds"] = grace
    source = (ROLE / "templates/compose.yaml.j2").read_text()
    return yaml.safe_load(ENV.from_string(source).render(settings))["services"]


def blueprint():
    class Loader(yaml.SafeLoader):
        pass

    Loader.add_constructor("!Env", lambda l, n: GROUP if n.value == "FREEIPA_ADMIN_GROUP_UUID" else n.value)
    Loader.add_constructor("!File", lambda l, n: n.value)
    Loader.add_constructor("!KeyOf", lambda l, n: n.value)
    Loader.add_constructor("!Find", lambda l, n: l.construct_sequence(n, deep=True)[1][1])

    def fmt(loader, node):
        pattern, *args = loader.construct_sequence(node, deep=True)
        return pattern % tuple(args)

    Loader.add_constructor("!Format", fmt)
    return yaml.load((ROLE / "templates/freeipa-pilot.yaml.j2").read_text(), Loader=Loader)


class PilotTests(unittest.TestCase):
    def test_opt_in_worker_only(self):
        self.assertIs(DEFAULTS["authentik_freeipa_enabled"], False)
        disabled = compose(False)
        self.assertNotIn("FREEIPA_", str(disabled))
        self.assertNotIn("/blueprints", str(disabled))
        enabled = compose(True)
        for name in ("server", "postgresql"):
            self.assertEqual(disabled[name], enabled[name])
        worker = enabled["worker"]
        self.assertEqual(worker["environment"]["FREEIPA_PASSWORD"], "test$$only")
        self.assertTrue(any(v.endswith(":/blueprints/custom:ro") for v in worker["volumes"]))

    def test_optional_migration_grace_preserves_image_probe(self):
        for service in ("server", "worker"):
            self.assertNotIn("healthcheck", compose(False)[service])
            self.assertEqual(compose(True, 600)[service]["healthcheck"], {"start_period": "600s"})

    def test_verified_source(self):
        cert, mapping, source = blueprint()["entries"]
        self.assertEqual(cert["attrs"], {"certificate_data": "/blueprints/custom/freeipa-ca.pem"})
        attrs = source["attrs"]
        self.assertEqual(attrs["peer_certificate"], cert["id"])
        self.assertEqual(attrs["user_matching_mode"], "username_deny")
        self.assertNotIn("group_matching_mode", attrs)
        self.assertFalse(DEFAULTS["authentik_freeipa_identifier_matching_verified"])
        self.assertEqual(attrs["object_uniqueness_field"], "ipaUniqueID")
        self.assertEqual(attrs["group_membership_field"], "memberOf")
        self.assertEqual(attrs["user_membership_attribute"], "distinguishedName")
        for key in ("sni", "sync_users", "sync_groups", "lookup_groups_from_user"):
            self.assertIs(attrs[key], True)
        for key in ("start_tls", "sync_users_password", "sync_group_hierarchy",
                    "password_login_update_internal_password", "delete_not_found_objects"):
            self.assertIs(attrs[key], False)
        self.assertEqual(attrs["group_property_mappings"],
                         ["goauthentik.io/sources/ldap/openldap-cn", mapping["id"]])
        self.assertEqual([m.split("/")[-1] for m in attrs["user_property_mappings"]],
                         ["default-name", "default-mail", "openldap-uid"])

    def test_matching_mode_guard(self):
        tasks = yaml.safe_load((ROLE / "tasks/main.yaml").read_text().replace("!unsafe ", ""))
        checks = [ENV.compile_expression(c) for c in tasks[0]["ansible.builtin.assert"]["that"]
                  if "matching_verified" in c or "verified_group_matching_mode" in c]
        self.assertEqual(len(checks), 2)
        self.assertEqual(DEFAULTS["authentik_freeipa_verified_group_matching_mode"], "")
        for mode, expected in (("identifier", True), ("name_deny", True), ("name_link", False), ("", False)):
            self.assertEqual(all(c(authentik_freeipa_identifier_matching_verified=True,
                                   authentik_freeipa_verified_group_matching_mode=mode) for c in checks), expected)
        self.assertFalse(all(c(authentik_freeipa_identifier_matching_verified=False,
                               authentik_freeipa_verified_group_matching_mode="name_deny") for c in checks))

    def test_group_expression_fails_closed(self):
        expression = blueprint()["entries"][1]["attrs"]["expression"]
        ns = {"list_flatten": lambda v: v[0] if isinstance(v, list) else v}
        from textwrap import indent
        exec("def evaluate(ldap):\n" + indent(expression, "    "), ns)
        for uid, expected in ((GROUP, True), ([GROUP], True), (USER, False), (None, False)):
            self.assertEqual(ns["evaluate"]({"ipaUniqueID": uid}), {"is_superuser": expected})

    def test_reader_guard(self):
        values = dict(authentik_freeipa_uri="ldaps://ipa.example.invalid",
                      authentik_freeipa_reader_uid="reader",
                      authentik_freeipa_base_dn="dc=example,dc=invalid",
                      authentik_freeipa_bind_dn="uid=reader,cn=sysaccounts,cn=etc,dc=example,dc=invalid",
                      authentik_freeipa_pilot_uuid=USER, authentik_freeipa_admin_group_uuid=GROUP,
                      authentik_freeipa_user_filter="(&(objectClass=posixAccount)(uid=pilot))",
                      authentik_freeipa_group_filter="(&(objectClass=groupOfNames)(cn=admins))",
                      authentik_freeipa_password="fixture", ansible_check_mode=True)
        checks = [ENV.compile_expression(c) for c in READER["tasks"][0]["ansible.builtin.assert"]["that"]]
        def accepts(**changes):
            return all(check(**{**values, **changes}) for check in checks)
        self.assertTrue(accepts())
        self.assertFalse(accepts(ansible_check_mode=False))
        self.assertTrue(accepts(ansible_check_mode=False, authentik_freeipa_apply_to=values["authentik_freeipa_uri"]))
        for key, bad in (("uri", "ldap://example.invalid"), ("user_filter", "(uid=*)"),
                         ("group_filter", "(cn=*)"), ("password", ""), ("admin_group_uuid", USER),
                         ("bind_dn", "cn=admin"), ("pilot_uuid", "-" * 36)):
            self.assertFalse(accepts(**{"authentik_freeipa_" + key: bad}))

    def test_reader_order_and_visibility(self):
        tasks = READER["tasks"]
        rules = READER["vars"]["reader_aci"]
        self.assertEqual(len(rules), 3)
        self.assertTrue(all("deny (" in rule and "authentik_freeipa_bind_dn" in rule for rule in rules))
        self.assertIn("memberOf", rules[2])
        for defaults in READER["module_defaults"].values():
            self.assertTrue(defaults["validate_certs"])
            self.assertEqual(defaults["sasl_class"], "gssapi")
            self.assertEqual(defaults["referrals_chasing"], "disabled")
        self.assertTrue(all(t["no_log"] for t in tasks))
        write = next(i for i, t in enumerate(tasks) if "community.general.ldap_attrs" in t)
        create = next(i for i, t in enumerate(tasks) if "community.general.ldap_entry" in t)
        self.assertLess(write, create)
        self.assertEqual(tasks[write]["community.general.ldap_attrs"]["state"], "present")
        self.assertIn("protected_suffix", tasks[write + 1]["failed_when"])
        self.assertIn("length == 0", tasks[create]["when"])
        search, verify = tasks[-1]["block"]
        self.assertIn("bind_pw", search["community.general.ldap_search"])
        self.assertIn("visible.results | length == 2", verify["ansible.builtin.assert"]["that"])

    def test_membership_and_identity_checks(self):
        checks = READER["tasks"][-1]["block"][1]["ansible.builtin.assert"]["that"]
        pilot = {"dn": "uid=pilot", "ipaUniqueID": USER, "memberOf": ["cn=admins"]}
        group = {"dn": "cn=admins", "ipaUniqueID": GROUP}
        ctx = dict(group_dn=group["dn"], authentik_freeipa_pilot_uuid=USER,
                   authentik_freeipa_admin_group_uuid=GROUP,
                   targets={"results": [{"results": [pilot]}]})

        def accepts(user, *others):
            return all(ENV.compile_expression(test)(
                **ctx, pilot=user, visible={"results": [user, *others]}
            ) for test in checks)

        self.assertTrue(accepts(pilot, group))
        self.assertTrue(accepts(dict(pilot, memberOf="CN=ADMINS"), group))
        self.assertFalse(accepts(dict(pilot, memberOf=[]), group))
        self.assertFalse(accepts(pilot, dict(group, ipaUniqueID=USER)))
        self.assertFalse(accepts(pilot, group, group))

    def test_aci_drift_does_not_modify_existing_reader(self):
        task = next(t for t in READER["tasks"] if "current" in t.get("vars", {}))
        rules = READER["vars"]["reader_aci"]
        dn = "uid=reader,cn=sysaccounts,cn=etc,dc=example"
        existing = {"dn": dn, "objectClass": ["account", "top", "simpleSecurityObject"]}

        def accepts(current):
            ctx = dict(reader_aci=rules, current=current, suffix={"results": [{}]},
                       existing_reader={"results": [existing]}, authentik_freeipa_bind_dn=dn)
            return all(ENV.compile_expression(test)(**ctx)
                       for test in task["ansible.builtin.assert"]["that"])

        self.assertTrue(accepts(rules))
        self.assertFalse(accepts(rules[:-1]))
        self.assertFalse(accepts([*rules, "unexpected rule"]))

    def test_ca_check_rejects_private_or_missing_input(self):
        import subprocess
        import sys
        import tempfile

        tasks = yaml.load((ROLE / "tasks/main.yaml").read_text(), Loader=yaml.BaseLoader)
        guard = next(t for t in tasks if t["name"].startswith("Require a single public CA"))
        code = guard["ansible.builtin.command"]["argv"][2]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ca.pem"
            for data in (None, "-----BEGIN PRIVATE KEY-----", "invalid certificate"):
                if data is not None:
                    path.write_text(data)
                result = subprocess.run([sys.executable, "-c", code, str(path)], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
