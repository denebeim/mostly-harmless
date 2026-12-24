import json
import unittest
from pathlib import Path

import jinja2
import yaml


class AuthentikUpgradeTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.stages = yaml.safe_load(
            (self.root / "roles/authentik/defaults/main.yaml").read_text()
        )["authentik_upgrade_stages"]
        self.template = jinja2.Environment(
            loader=jinja2.FileSystemLoader(
                str(self.root / "roles/authentik/templates")
            )
        )
        self.template.filters["to_json"] = json.dumps
        self.template.filters["combine"] = lambda left, right: {**left, **right}
        self.template.filters["bool"] = bool

    def render(self, stage):
        values = self.stages[stage]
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
            authentik_data_dir="/srv/authentik",
        )

    def test_release_stages_pin_latest_supported_streams(self):
        self.assertEqual(
            [
                self.stages[key]["image"].rsplit(":", 1)[1]
                for key in (
                    "2025.6",
                    "2025.8",
                    "2025.10",
                    "2025.12",
                    "2026.2",
                    "2026.5",
                    "2026.8",
                    "current",
                )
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

    def test_pre_2025_10_compose_keeps_redis_and_legacy_media_mount(self):
        rendered = self.render("2025.8")
        self.assertIn("redis:/data", rendered)
        self.assertIn("AUTHENTIK_REDIS__HOST", rendered)
        self.assertIn('/srv/authentik/media:/media', rendered)

    def test_2025_10_removes_redis_without_changing_legacy_media_mount(self):
        rendered = self.render("2025.10")
        self.assertNotIn("redis:/data", rendered)
        self.assertNotIn("AUTHENTIK_REDIS__HOST", rendered)
        self.assertIn('/srv/authentik/media:/media', rendered)

    def test_2025_12_uses_data_mount_and_no_redis(self):
        rendered = self.render("2025.12")
        self.assertNotIn("redis:/data", rendered)
        self.assertIn('/srv/authentik:/data', rendered)
        self.assertNotIn('/srv/authentik/media:/media', rendered)


if __name__ == "__main__":
    unittest.main()
