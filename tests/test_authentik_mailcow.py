"""Synthetic checks for the opt-in Mailcow application, no service access."""
import json
import unittest
from pathlib import Path
from textwrap import indent

import yaml
from jinja2 import Environment, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/authentik"
DEFAULTS = yaml.safe_load((ROLE / "defaults/main.yaml").read_text())
VARS = {
    "MAILCOW_URL": "https://mail.example.invalid",
    "MAILCOW_USERNAME": "pilot",
    "MAILCOW_MAILBOX": "pilot@example.invalid",
    "MAILCOW_OIDC_CLIENT_ID": "fixture-client",
    "MAILCOW_OIDC_CLIENT_SECRET": "fixture$secret",
}

def load_blueprint():
    class Loader(yaml.SafeLoader):
        pass
    Loader.add_constructor("!Env", lambda l, n: VARS[n.value])
    Loader.add_constructor("!KeyOf", lambda l, n: n.value)
    Loader.add_constructor("!Find", lambda l, n: l.construct_sequence(n, deep=True))
    def fmt(loader, node):
        pattern, *args = loader.construct_sequence(node, deep=True)
        return pattern % tuple(args)
    Loader.add_constructor("!Format", fmt)
    return yaml.load((ROLE / "templates/mailcow.yaml.j2").read_text(), Loader=Loader)

def render(enabled):
    env = Environment(undefined=StrictUndefined)
    env.filters.update(to_json=json.dumps, bool=bool, combine=lambda a, b: {**a, **b})
    settings = dict(DEFAULTS, authentik_image="ghcr.io/goauthentik/server:2026.11.1",
                    authentik_secret_key="fixture", authentik_db_password="fixture",
                    authentik_base_url="https://sso.example.invalid",
                    authentik_data_dir="/srv/test", authentik_freeipa_enabled=True,
                    authentik_mailcow_enabled=enabled)
    for key, value in VARS.items():
        settings["authentik_" + key.lower().replace("oidc_", "")] = value
    return yaml.safe_load(env.from_string((ROLE / "templates/compose.yaml.j2").read_text()).render(settings))["services"]

class MailcowTests(unittest.TestCase):
    def test_opt_in_secrets_worker_only(self):
        self.assertFalse(DEFAULTS["authentik_mailcow_enabled"])
        off, on = render(False), render(True)
        self.assertEqual(off["server"], on["server"])
        self.assertEqual(off["postgresql"], on["postgresql"])
        self.assertNotIn("MAILCOW_OIDC_CLIENT_SECRET", off["worker"]["environment"])
        self.assertEqual(on["worker"]["environment"]["MAILCOW_OIDC_CLIENT_SECRET"], "fixture$$secret")

    def test_application_mapping_and_binding(self):
        from types import SimpleNamespace
        email, template, provider, application, binding = load_blueprint()["entries"]
        ns = {}
        exec("def evaluate(request):\n" + indent(email["attrs"]["expression"], "    "), ns)
        for username, expected in (("pilot", {"email": "pilot@example.invalid", "email_verified": False}),
                                   ("other", {})):
            self.assertEqual(ns["evaluate"](SimpleNamespace(user=SimpleNamespace(username=username))), expected)
        self.assertEqual(template["attrs"]["expression"].strip(), "return {}")
        self.assertEqual(provider["attrs"]["grant_types"], ["authorization_code", "refresh_token"])
        self.assertEqual(provider["attrs"]["redirect_uris"], [{"matching_mode":"strict","url":"https://mail.example.invalid/"}])
        self.assertEqual(application["attrs"]["provider"], provider["id"])
        self.assertEqual(binding["identifiers"]["target"], application["id"])
        self.assertEqual(binding["attrs"]["user"], ["authentik_core.user", ["username", "pilot"]])
        self.assertTrue(binding["attrs"]["enabled"])
        self.assertFalse(binding["attrs"]["negate"])
