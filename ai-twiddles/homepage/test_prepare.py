import argparse
import copy
import json
import tempfile
import unittest
from pathlib import Path

import prepare

DOMAINS = {"site_parent_domain":"example.invalid", "site_local_label":"lan"}
HOSTS = {"example-hypervisor"}
EXAMPLE = json.loads((Path(__file__).parent / "routes.example.json").read_text())


class TestHomepage(unittest.TestCase):
    def test_model_derives_domains_and_roles(self):
        routes, stage = prepare.resolve_catalog(DOMAINS, HOSTS, EXAMPLE)
        self.assertEqual(stage["public"], "www.lan.example.invalid")
        self.assertEqual(routes["household"][1]["href"], "https://mail.example.invalid/SOGo")
        self.assertEqual(routes["household"][1]["tabs"][0]["href"], "https://mail.example.invalid/user")
        self.assertEqual(routes["admin"][0]["href"], "https://example-hypervisor.lan.example.invalid:8006/")
        self.assertNotIn("themed", routes["admin"][0])
        self.assertEqual(len(routes["public"]), 1)

    def test_reject_native_theme(self):
        model = copy.deepcopy(EXAMPLE)
        model["admin"][0]["themed"] = True
        with self.assertRaises(ValueError):
            prepare.resolve_catalog(DOMAINS, HOSTS, model)

    def test_reject_public_native(self):
        model = copy.deepcopy(EXAMPLE)
        model["public"].append(model["admin"][0])
        with self.assertRaises(ValueError):
            prepare.resolve_catalog(DOMAINS, HOSTS, model)

    def test_unknown_managed_host(self):
        with self.assertRaises(ValueError):
            prepare.resolve_catalog(DOMAINS, set(), EXAMPLE)

    def test_reject_url_credentials(self):
        model = copy.deepcopy(EXAMPLE)
        model["public"][0]["target"]["external_url"] = "https://user:password@example.org/"
        with self.assertRaises(ValueError):
            prepare.resolve_catalog(DOMAINS, HOSTS, model)

    def test_generated_isolation_and_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            art=root/"art"
            art.mkdir()
            for name in prepare.ART:
                (art/f"{name}.webp").write_bytes(b"fixture")
            for stage in (False, True):
                output=root/("staging" if stage else "loopback")
                a=argparse.Namespace(image="ghcr.io/gethomepage/homepage@sha256:"+"0"*64,output=output,artwork=art,lan_stage=stage)
                prepare.build(a,(DOMAINS, HOSTS, EXAMPLE))
                for role, port in prepare.ROLES.items():
                    config=output/role/"config"
                    compose=json.loads((output/role/"compose.yaml").read_text())["services"]["homepage"]
                    self.assertEqual(compose["ports"], [f"127.0.0.1:{port}:3000"])
                    self.assertEqual("env_file" in compose, role!="public")
                    self.assertNotIn("docker.sock",str(compose))
                    manifest=(config/"custom.js").read_text().splitlines()[0]
                    services=(config/"services.yaml").read_text()
                    if role=="public":
                        self.assertNotIn("example-hypervisor",services+manifest)
                        self.assertNotIn("mail.example.invalid",services+manifest)
                        self.assertNotIn("example-console",services+manifest)
                    if role=="admin":
                        self.assertIn("example-console",manifest)
                        self.assertNotIn("example-hypervisor",manifest)
                self.assertEqual((output/"staging-origins.json").exists(),stage)


if __name__ == "__main__":
    unittest.main()
