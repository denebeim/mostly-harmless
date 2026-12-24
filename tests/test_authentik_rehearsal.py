import unittest
from pathlib import Path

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
        role = playbook[0]["roles"][0]
        self.assertIn("'docker' in (vm.tags | default([]))", role["when"])


if __name__ == "__main__":
    unittest.main()
