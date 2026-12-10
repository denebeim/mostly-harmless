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


    def test_nfs_only_fresh_apply_and_repeat(self):
        p = {
            "proxmox_host": "pve.example", "vmid": 613, "vm_storage": "nfs",
            "pool": "tank", "home_dataset": "homes", "home_quota_gib": 16,
            "home_clients": ["192.168.250.31", "192.168.250.32"],
            "vm_images_dataset": "vm_images", "vm_images_quota_gib": 8,
            "vm_images_client": "192.168.250.40",
        }
        appliance = storage.Appliance(p)
        rows = {
            "pool": [], "pool.dataset": [], "sharing.nfs": [],
            "service": [{"id": 1, "service": "nfs", "enable": False, "state": "STOPPED"}],
        }
        protocols = ["NFSV3"]

        def middleware(method, *params, job=False):
            resource, _, action = method.rpartition(".")
            if method == "pool.import_find":
                return []
            if method == "nfs.config":
                return {"protocols": protocols.copy()}
            if method == "nfs.update":
                protocols[:] = params[0]["protocols"]
                return
            if action == "query":
                return rows[resource]
            if method == "pool.create":
                disks = params[0]["topology"]["data"][0]["disks"]
                rows["pool"].append({
                    "name": "tank", "status": "ONLINE",
                    "topology": {"data": [{
                        "type": "MIRROR", "children": [{"disk": disk} for disk in disks],
                    }]},
                })
            elif method == "pool.dataset.create":
                dataset = params[0]
                rows["pool.dataset"].append({
                    "id": dataset["name"], "type": dataset["type"],
                    "quota": {"rawvalue": str(dataset["quota"])},
                    "acltype": {"value": "posix"}, "aclmode": {"value": "discard"},
                })
            elif method == "sharing.nfs.create":
                rows["sharing.nfs"].append({
                    "aliases": [], "maproot_user": None, "maproot_group": None,
                    "mapall_user": None, "mapall_group": None, **params[0],
                })
            elif method == "service.update":
                rows["service"][0].update(params[1])
            elif method == "service.start":
                rows["service"][0]["state"] = "RUNNING"
                return True
            else:
                self.fail(f"Unexpected middleware call: {method}")

        appliance.call = Mock(side_effect=middleware)
        disks = ["sdb", "sdc"]
        appliance.configure(disks)
        plan = appliance.changes.copy()
        self.assertEqual(len(plan), 8)
        self.assertEqual(rows["pool"], [])

        appliance.apply = True
        appliance.changes.clear()
        appliance.configure(disks)
        self.assertEqual(appliance.changes, plan)
        homes, images = rows["sharing.nfs"]
        self.assertEqual(homes["path"], "/mnt/tank/homes")
        self.assertEqual(homes["hosts"], p["home_clients"])
        self.assertIsNone(homes["maproot_user"])
        self.assertEqual(images["path"], "/mnt/tank/vm_images")
        self.assertEqual(images["hosts"], [p["vm_images_client"]])
        self.assertEqual((images["maproot_user"], images["maproot_group"]), ("root", "root"))
        self.assertEqual(protocols, ["NFSV3", "NFSV4"])

        appliance.changes.clear()
        appliance.configure(disks)
        self.assertEqual(appliance.changes, [])
        self.assertTrue(all(not call.args[0].startswith("iscsi.") for call in appliance.call.call_args_list))

        rows["sharing.nfs"].append({"path": "/mnt/unrelated"})
        with self.assertRaisesRegex(ValueError, "Unrelated sharing.nfs resources"):
            appliance.configure(disks)
