import fnmatch
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from jinja2 import Environment
import yaml


ROOT = Path(__file__).resolve().parents[1]


class AuthentikRehearsalTest(unittest.TestCase):
    def test_standalone_playbook_is_opt_in_and_uses_authentik_role(self):
        playbook = yaml.safe_load((ROOT / "authentik.yaml").read_text())
        self.assertEqual(len(playbook), 1)
        self.assertEqual(playbook[0]["roles"][0]["role"], "authentik")
        self.assertEqual(playbook[0]["roles"][0]["when"], "authentik_manage | bool")
        self.assertIn("authentik", playbook[0]["roles"][0]["tags"])

    def test_docker_playbook_accepts_declared_tag_for_single_vm_rehearsal(self):
        playbook = yaml.safe_load((ROOT / "install_docker.yaml").read_text())
        hosts = Environment().from_string(playbook[0]["hosts"]).render(
            vm={"name": "authentik-rehearsal"}
        )
        role = playbook[0]["roles"][0]
        condition = Environment().compile_expression(role["when"])
        self.assertEqual(hosts, "authentik-rehearsal")
        self.assertTrue(fnmatch.fnmatchcase("authentik-rehearsal", hosts))
        self.assertFalse(fnmatch.fnmatchcase("services", hosts))
        self.assertTrue(condition(group_names=[], vm={"tags": ["docker"]}))
        self.assertFalse(condition(group_names=[], vm={"tags": []}))
        self.assertFalse(condition(group_names=[], vm={"tags": ["monitoring"]}))
        self.assertTrue(condition(group_names=["tag_docker"], vm={"tags": []}))

    def test_current_compose_topology_uses_data_mount_and_no_redis(self):
        source = (ROOT / "roles/authentik/templates/compose.yaml.j2").read_text()
        env = Environment()
        env.filters["to_json"] = json.dumps
        env.filters["bool"] = bool
        rendered = env.from_string(source).render(
            authentik_secret_key="test-secret-key",
            authentik_db_name="authentik",
            authentik_db_user="authentik",
            authentik_db_password="test-password",
            authentik_base_url="https://authentik.example.invalid",
            authentik_postgres_image="postgres:16-alpine",
            authentik_image="ghcr.io/goauthentik/server:2026.11.1",
            authentik_http_port=9000,
            authentik_https_port=9443,
            authentik_data_dir="/home/authentik/data",
            authentik_worker_enabled=True,
        )
        compose = yaml.safe_load(rendered)
        self.assertNotIn("redis", compose["services"])
        self.assertIn("AUTHENTIK_WEB__BASE_URL", compose["services"]["server"]["environment"])
        for service_name in ("server", "worker"):
            mounts = compose["services"][service_name]["volumes"]
            self.assertIn("/home/authentik/data/media:/data/media", mounts)
            self.assertIn("/home/authentik/data/custom-templates:/templates", mounts)
        self.assertIn("/home/authentik/data/certs:/certs", compose["services"]["worker"]["volumes"])

    def test_rehearsal_example_pins_current_image_and_paths(self):
        example = yaml.safe_load((ROOT / "authentik-rehearsal.example.yaml").read_text())
        self.assertEqual(example["authentik_image"], "ghcr.io/goauthentik/server:2026.11.1")
        self.assertEqual(example["authentik_project_dir"], "/home/authentik")
        self.assertEqual(example["authentik_data_dir"], "/home/authentik/data")
        self.assertTrue(example["authentik_allow_existing_project_reconcile"])
        self.assertIsNone(re.search(r":latest$", example["authentik_image"]))

    def test_existing_project_reconciliation_is_opt_in_and_image_guarded(self):
        defaults = yaml.safe_load((ROOT / "roles/authentik/defaults/main.yaml").read_text())
        tasks_source = (ROOT / "roles/authentik/tasks/main.yaml").read_text()
        self.assertFalse(defaults["authentik_allow_existing_project_reconcile"])
        self.assertIn("Refuse implicit Authentik image changes to an existing project", tasks_source)

    def test_secret_generator_creates_private_file_without_overwrite(self):
        generator = ROOT / "scripts/generate_authentik_rehearsal_env.py"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rehearsal.env"
            subprocess.run(
                [sys.executable, str(generator), str(path), "--base-url", "http://rehearsal.invalid:9000"],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            content = path.read_text()
            self.assertIn("AUTHENTIK_DB_PASSWORD=", content)
            self.assertIn("AUTHENTIK_SECRET_KEY=", content)
            self.assertIn("AUTHENTIK_ADMIN_PASSWORD=", content)
            self.assertIn("AUTHENTIK_WEB__BASE_URL=http://rehearsal.invalid:9000", content)
            rerun = subprocess.run(
                [sys.executable, str(generator), str(path), "--base-url", "http://rehearsal.invalid:9000"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(rerun.returncode, 0)
            self.assertEqual(path.read_text(), content)

    def test_initial_migrations_have_a_bounded_long_health_wait(self):
        defaults = yaml.safe_load((ROOT / "roles/authentik/defaults/main.yaml").read_text())
        self.assertEqual(defaults["authentik_wait_timeout"], 900)


if __name__ == "__main__":
    unittest.main()
