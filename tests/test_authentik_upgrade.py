import importlib.util
import json
import unittest
from pathlib import Path

import jinja2
import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "authentik_upgrade", ROOT / "scripts/authentik_upgrade.py"
)
authentik_upgrade = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(authentik_upgrade)


class AuthentikUpgradeTest(unittest.TestCase):
    def setUp(self):
        self.root = ROOT
        self.stages = yaml.safe_load(
            (self.root / "roles/authentik/defaults/main.yaml").read_text()
        )["authentik_upgrade_catalog"]
        self.template = jinja2.Environment(
            loader=jinja2.FileSystemLoader(
                str(self.root / "roles/authentik/templates")
            )
        )
        self.template.filters["to_json"] = json.dumps
        self.template.filters["combine"] = lambda left, right: {**left, **right}
        self.template.filters["bool"] = bool

    def render(self, version):
        values = self.stages[version]
        return self.template.get_template("compose.yaml.j2").render(
            authentik_secret_key="synthetic-secret",
            authentik_db_password="synthetic-password",
            authentik_db_name="authentik",
            authentik_db_user="authentik",
            authentik_postgres_image="postgres:16-alpine",
            authentik_redis_image="redis:alpine",
            authentik_image=values["image"],
            authentik_http_port=9000,
            authentik_https_port=9443,
            authentik_worker_enabled=True,
            authentik_redis_enabled=values["redis_enabled"],
            authentik_data_mount=values["data_mount"],
            authentik_data_dir="/srv/authentik/data",
            authentik_legacy_media_dir="/srv/authentik/media",
            authentik_custom_templates_dir="/srv/authentik/custom-templates",
            authentik_certs_dir="/srv/authentik/certs",
            authentik_postgres_volume="authentik_database",
            authentik_redis_volume="authentik_redis",
        )

    def test_release_stages_pin_latest_supported_streams(self):
        self.assertEqual(
            [
                self.stages[key]["image"].rsplit(":", 1)[1]
                for key in self.stages
            ],
            [
                "2025.6.4",
                "2025.8.6",
                "2025.10.4",
                "2025.12.6",
                "2026.2.7",
                "2026.5.10",
                "2026.8.7",
                "2026.11.1",
            ],
        )

    def test_transition_guard_allows_same_or_next_and_rejects_skip_or_downgrade(self):
        versions = tuple(self.stages)
        self.assertEqual(
            authentik_upgrade.validate_transition("2025.6.4", "2025.6.4", versions),
            "same-version reconciliation",
        )
        self.assertEqual(
            authentik_upgrade.validate_transition("2025.6.4", "2025.8.6", versions),
            "next release transition",
        )
        for current, target in (
            ("2025.6.4", "2025.10.4"),
            ("2025.8.6", "2025.6.4"),
            ("2025.6.4", "2030.1.0"),
        ):
            with self.subTest(current=current, target=target):
                with self.assertRaises(ValueError):
                    authentik_upgrade.validate_transition(current, target, versions)

    def test_storage_mount_uses_only_dedicated_data_directory(self):
        defaults = yaml.safe_load(
            (self.root / "roles/authentik/defaults/main.yaml").read_text()
        )
        self.assertEqual(defaults["authentik_data_dir"], "{{ authentik_project_dir }}/data")
        current = self.render("2025.12.6")
        self.assertIn('/srv/authentik/data:/data', current)
        self.assertIn('/srv/authentik/data:/data', current.split('  worker:', 1)[1])
        self.assertNotIn('/srv/authentik:/data', current)
        self.assertNotIn('/srv/authentik/data/.envrc', current)
        self.assertIn("name: authentik_database", current)
        self.assertIn('/srv/authentik/custom-templates:/templates:ro', current)
        self.assertIn('/srv/authentik/certs:/certs:ro', current)

    def test_mount_validation_handles_synthetic_inspection_layouts(self):
        # Synthetic Docker inspection fixtures: destination=source, matching the
        # role's docker inspect format. These are not production evidence.
        server = (
            "/media=/srv/synthetic/authentik/media\n"
            "/templates=/srv/synthetic/authentik/templates\n"
        )
        worker = "/certs=/srv/synthetic/authentik/certs\n"
        args = dict(
            stage="legacy",
            templates_source="/srv/synthetic/authentik/templates",
            certs_source="/srv/synthetic/authentik/certs",
            legacy_media_source="/srv/synthetic/authentik/media",
            data_source="/srv/synthetic/authentik/data",
        )
        authentik_upgrade.validate_mounts(server, worker, **args)

        with self.assertRaisesRegex(ValueError, "Server mount /media"):
            authentik_upgrade.validate_mounts(
                server.replace("/media=/srv/synthetic", "/srv/synthetic=/media"),
                worker,
                **args,
            )
        with self.assertRaisesRegex(ValueError, "Server mount /media"):
            authentik_upgrade.validate_mounts(
                server.replace("/media=/srv/synthetic/authentik/media\n", ""),
                worker,
                **args,
            )
        with self.assertRaisesRegex(ValueError, "Server mount /templates"):
            authentik_upgrade.validate_mounts(
                server.replace("/templates=", "/worker-templates="), worker, **args
            )
        with self.assertRaisesRegex(ValueError, "Worker mount /certs"):
            authentik_upgrade.validate_mounts(server, "", **args)

        current_server = (
            "/data=/srv/synthetic/authentik/data\n"
            "/templates=/srv/synthetic/authentik/templates\n"
        )
        authentik_upgrade.validate_mounts(current_server, worker, **{**args, "stage": "current"})
        with self.assertRaisesRegex(ValueError, "Server mount /data"):
            authentik_upgrade.validate_mounts(
                current_server, worker, **{**args, "stage": "current", "data_source": "/srv/synthetic/wrong-data"}
            )

    def test_pre_2025_10_compose_keeps_redis_and_legacy_media_mount(self):
        rendered = self.render("2025.8.6")
        self.assertIn("redis:/data", rendered)
        self.assertIn("AUTHENTIK_REDIS__HOST", rendered)
        self.assertIn('/srv/authentik/media:/media', rendered)
        self.assertIn("name: authentik_redis", rendered)

    def test_2025_10_removes_redis_without_changing_legacy_media_mount(self):
        rendered = self.render("2025.10.4")
        self.assertNotIn("redis:/data", rendered)
        self.assertNotIn("AUTHENTIK_REDIS__HOST", rendered)
        self.assertIn('/srv/authentik/media:/media', rendered)
        self.assertNotIn("name: authentik_redis", rendered)

    def test_2025_12_uses_data_mount_and_no_redis(self):
        rendered = self.render("2025.12.6")
        self.assertNotIn("redis:/data", rendered)
        self.assertIn('/srv/authentik/data:/data', rendered)
        self.assertNotIn('/srv/authentik/media:/media', rendered)

    def test_rendering_is_idempotent(self):
        self.assertEqual(self.render("2025.8.6"), self.render("2025.8.6"))

    def test_transition_helper_reads_same_catalog_as_role(self):
        loaded = authentik_upgrade.load_catalog(
            self.root / "roles/authentik/defaults/main.yaml"
        )
        self.assertEqual(tuple(loaded), tuple(self.stages))

    def test_script_is_not_ignored(self):
        import subprocess

        result = subprocess.run(
            ["git", "check-ignore", "scripts/authentik_upgrade.py"],
            cwd=self.root,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
