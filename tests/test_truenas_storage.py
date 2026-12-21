import importlib.util
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "truenas_storage.py"
SPEC = importlib.util.spec_from_file_location("truenas_storage", SCRIPT)
storage = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(storage)


class StorageGuards(TestCase):
    def test_refuses_profiles_outside_the_lab_before_remote_commands(self):
        with self.assertRaisesRegex(ValueError, "Invalid lab VM ID"):
            storage.Appliance({"proxmox_host": "pve.example", "vmid": 310})
        appliance = storage.Appliance({"proxmox_host": "pve.example", "vmid": 603, "mode": "existing"})
        appliance.remote = Mock()
        with self.assertRaisesRegex(ValueError, "isolated lab profile"):
            appliance.verify()
        appliance.remote.assert_not_called()

    def test_pool_must_use_exact_data_disks(self):
        appliance = storage.Appliance({"proxmox_host": "pve.example", "vmid": 603, "pool": "tank"})
        appliance.find = Mock(return_value={
            "status": "ONLINE",
            "topology": {"data": [{"type": "MIRROR", "children": [{"disk": "sda"}, {"disk": "sdb"}]}]},
        })
        appliance.call = Mock()
        with self.assertRaisesRegex(ValueError, "Unexpected pool topology"):
            appliance.configure(["sdb", "sdc"])
        appliance.call.assert_not_called()

    def test_existing_export_with_unexpected_clients_is_refused(self):
        appliance = storage.Appliance({"proxmox_host": "pve.example", "vmid": 603})
        appliance.find = Mock(return_value={"path": "/mnt/tank/homes", "hosts": []})
        appliance.call = Mock()
        with self.assertRaisesRegex(ValueError, "Unexpected sharing.nfs settings"):
            appliance.ensure("sharing.nfs", {"path": "/mnt/tank/homes"},
                             {"path": "/mnt/tank/homes", "hosts": ["192.168.250.31"]})
        appliance.call.assert_not_called()

    def test_default_records_creates_without_api_writes(self):
        appliance = storage.Appliance({"proxmox_host": "pve.example", "vmid": 603})
        appliance.call = Mock(return_value=[])
        body = {"path": "/mnt/tank/homes", "hosts": ["192.168.250.31"]}
        self.assertEqual(appliance.ensure("sharing.nfs", {"path": body["path"]}, body), {})
        self.assertEqual(appliance.changes, ["sharing.nfs.create"])
        appliance.call.assert_called_once_with("sharing.nfs.query")


    def test_refuses_an_unrelated_export_before_starting_service(self):
        appliance = storage.Appliance({"proxmox_host": "pve.example", "vmid": 603})
        appliance.call = Mock(return_value=[{"path": "/mnt/other/homes"}])
        with self.assertRaisesRegex(ValueError, "Unrelated sharing.nfs resources"):
            appliance.ensure("sharing.nfs", {"path": "/mnt/tank/homes"}, {"path": "/mnt/tank/homes"})
        appliance.call.assert_called_once_with("sharing.nfs.query")

    def test_midclt_version_and_bare_boolean_responses(self):
        appliance = storage.Appliance({"proxmox_host": "pve.example", "vmid": 603})
        appliance.guest = Mock(side_effect=["TrueNAS-SCALE-24.10.2.4", "True", "False"])
        self.assertEqual(appliance.call("system.version"), "TrueNAS-SCALE-24.10.2.4")
        self.assertIs(appliance.call("service.start", "nfs"), True)
        self.assertIs(appliance.call("service.start", "nfs"), False)

    def test_create_requeries_a_resource_instead_of_using_a_returned_id(self):
        appliance = storage.Appliance({"proxmox_host": "pve.example", "vmid": 603})
        appliance.apply = True
        portal = {"id": 7, "comment": "Lab", "listen": [{"ip": "192.0.2.1", "port": 3260}]}
        appliance.find = Mock(side_effect=[None, portal])
        appliance.call = Mock(return_value=7)
        self.assertEqual(
            appliance.ensure("iscsi.portal", {"comment": "Lab"}, {"comment": "Lab"}, portal),
            portal,
        )
        appliance.call.assert_called_once_with("iscsi.portal.create", {"comment": "Lab"}, job=False)
