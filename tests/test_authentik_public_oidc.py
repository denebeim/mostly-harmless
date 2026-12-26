import unittest
from pathlib import Path
import json
import yaml
from jinja2 import Environment, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/authentik"

class PublicOIDCTests(unittest.TestCase):
    def test_public_client_is_per_user_and_strict(self):
        loader = type("BlueprintLoader", (yaml.SafeLoader,), {})
        loader.add_constructor("!Find", lambda l, n: l.construct_sequence(n, deep=True))
        loader.add_constructor("!KeyOf", lambda l, n: n.value)
        env = Environment(undefined=StrictUndefined)
        env.filters["to_json"] = json.dumps
        item = dict(name="Fixture", slug="fixture-1", client_id="client-test",
                    url="https://example.invalid:9444", callback_path="/auth/callback",
                    username="fixture-user")
        doc = yaml.load(env.from_string((ROLE / "templates/public-oidc.yaml.j2").read_text()).render(item=item), Loader=loader)
        provider, app, binding = doc["entries"]
        self.assertEqual(provider["attrs"]["client_type"], "public")
        self.assertEqual(provider["attrs"]["client_secret"], "")
        self.assertEqual(provider["attrs"]["grant_types"], ["authorization_code", "refresh_token"])
        self.assertEqual(provider["attrs"]["redirect_uris"], [{"matching_mode":"strict","url":"https://example.invalid:9444/auth/callback"}])
        self.assertEqual(app["attrs"]["provider"], provider["id"])
        self.assertEqual(binding["attrs"]["user"], ["authentik_core.user", ["username", "fixture-user"]])
        self.assertTrue(binding["attrs"]["enabled"])
        self.assertFalse(binding["attrs"]["negate"])
