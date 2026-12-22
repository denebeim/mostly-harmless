import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]

class MonitoringProfileTests(unittest.TestCase):
    def test_vm_playbook_includes_monitoring(self):
        vm_playbook = yaml.safe_load((ROOT / "vm.yaml").read_text(encoding="utf-8"))
        app_play = next(play for play in vm_playbook if play.get("name") == "Install applications selected by the VM tags")
        role_names = [r.get("role") for r in app_play.get("roles", [])]
        self.assertIn("machines/monitoring", role_names)
        
        monitoring_entry = next(r for r in app_play.get("roles", []) if r.get("role") == "machines/monitoring")
        self.assertIn("'tag_monitoring' in group_names", monitoring_entry.get("when", ""))

    def test_configure_monitoring_playbook(self):
        playbook = yaml.safe_load((ROOT / "configure_monitoring.yaml").read_text(encoding="utf-8"))
        self.assertEqual(len(playbook), 2)
        validation_play = playbook[0]
        self.assertEqual(validation_play.get("name"), "Validate site repository before monitoring operations")
        config_play = playbook[1]
        self.assertEqual(config_play.get("name"), "Configure monitoring on tagged hosts")
        role_names = [r.get("role") for r in config_play.get("roles", [])]
        self.assertIn("machines/monitoring", role_names)
        self.assertIn("{{ playbook_dir }}/pii/network/subnets.json", config_play.get("vars_files", []))

    def test_monitoring_role_defaults(self):
        defaults = yaml.safe_load((ROOT / "roles/machines/monitoring/defaults/main.yaml").read_text(encoding="utf-8"))
        self.assertTrue(defaults.get("monitoring_node_exporter_enabled"))
        self.assertIn("--collector.diskstats", defaults.get("monitoring_node_exporter_collector_flags", []))
        self.assertIn("--collector.mountstats", defaults.get("monitoring_node_exporter_collector_flags", []))
        self.assertIn("site_networks.lan.subnet", defaults.get("monitoring_allowed_network", ""))
