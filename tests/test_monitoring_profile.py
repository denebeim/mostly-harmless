import tempfile
import unittest
from pathlib import Path
import yaml
import json

ROOT = Path(__file__).resolve().parents[1]

from scripts.generate_monitoring_targets import generate_targets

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

    def test_monitoring_host_playbook(self):
        playbook = yaml.safe_load((ROOT / "monitoring_host.yaml").read_text(encoding="utf-8"))
        self.assertEqual(len(playbook), 3)
        validation_play = playbook[0]
        self.assertEqual(validation_play.get("name"), "Validate site repository before monitoring host provisioning")
        deploy_play = playbook[2]
        self.assertEqual(deploy_play.get("name"), "Deploy central monitoring stack (Prometheus, Grafana, Loki)")
        role_names = [r.get("role") for r in deploy_play.get("roles", [])]
        self.assertIn("monitoring_server", role_names)

    def test_monitoring_role_defaults(self):
        defaults = yaml.safe_load((ROOT / "roles/machines/monitoring/defaults/main.yaml").read_text(encoding="utf-8"))
        self.assertTrue(defaults.get("monitoring_node_exporter_enabled"))
        self.assertIn("--collector.diskstats", defaults.get("monitoring_node_exporter_collector_flags", []))
        self.assertIn("--collector.mountstats", defaults.get("monitoring_node_exporter_collector_flags", []))
        # Ensure no fallback literal CIDR is present; must strictly reference site_networks.lan.subnet
        self.assertEqual(defaults.get("monitoring_allowed_network"), "{{ site_networks.lan.subnet }}")

    def test_monitoring_role_requires_canonical_site_model(self):
        tasks = yaml.safe_load((ROOT / "roles/machines/monitoring/tasks/main.yaml").read_text(encoding="utf-8"))
        assert_task = tasks[0]
        self.assertEqual(assert_task.get("name"), "Require canonical site network model")
        conditions = assert_task.get("ansible.builtin.assert", {}).get("that", [])
        self.assertIn("site_networks is defined", conditions)
        self.assertIn("site_networks.lan.subnet is defined", conditions)

    def test_monitoring_server_role_requires_canonical_site_model(self):
        tasks = yaml.safe_load((ROOT / "roles/monitoring_server/tasks/main.yaml").read_text(encoding="utf-8"))
        assert_task = tasks[0]
        self.assertEqual(assert_task.get("name"), "Require canonical site network model")
        conditions = assert_task.get("ansible.builtin.assert", {}).get("that", [])
        self.assertIn("site_networks is defined", conditions)
        self.assertIn("site_networks.lan.subnet is defined", conditions)

    def test_target_generation_from_hosts_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "hosts.csv"
            csv_path.write_text(
                "name,ip,mac,in_etc_hosts,zone_group\n"
                "router,192.168.42.1,aa:bb:cc:dd:ee:01,true,system\n"
                "services,192.168.42.2,,true,system\n"
                "eddie,192.168.42.132,aa:bb:cc:dd:ee:02,false,app\n",
                encoding="utf-8"
            )
            nodes, cadvisors = generate_targets(csv_path)
            # Router should be filtered out
            self.assertEqual(len(nodes), 2)
            self.assertEqual(nodes[0]["targets"], ["192.168.42.2:9100"])
            self.assertEqual(nodes[1]["targets"], ["192.168.42.132:9100"])
            # Services and eddie should both have cadvisor targets
            self.assertEqual(len(cadvisors), 2)
            self.assertEqual(cadvisors[0]["targets"], ["192.168.42.2:8080"])
            self.assertEqual(cadvisors[1]["targets"], ["192.168.42.132:8080"])

    def test_dashboard_json_validity(self):
        dashboards_dir = ROOT / "roles/monitoring_server/files/dashboards"
        for json_file in ["fleet.json", "storage.json", "containers.json"]:
            path = dashboards_dir / json_file
            self.assertTrue(path.is_file(), f"Missing dashboard: {json_file}")
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn("panels", data)
            self.assertTrue(len(data["panels"]) > 0)
