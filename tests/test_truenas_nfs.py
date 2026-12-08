import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import truenas_nfs


class NFSPlanTests(TestCase):
    def setUp(self):
        self.share = {
            "path": "/mnt/tank/homes", "aliases": [], "comment": "",
            "enabled": True, "hosts": ["192.168.250.31"], "networks": [],
            "ro": False, "security": ["SYS"], "maproot_user": None,
            "maproot_group": None, "mapall_user": None, "mapall_group": None,
        }
        self.nfs = dict.fromkeys(truenas_nfs.NFS_FIELDS)
        self.nfs["bindip"] = []
        self.policy = {
            "shares": [self.share], "nfs": self.nfs,
            "start_on_boot": True, "running": True,
        }
        self.appliance = Mock()
        self.appliance.profile = {
            "pool": "tank", "address": "192.168.250.30",
            "lab_network": "192.168.250.0/24",
        }
        self.appliance.find.return_value = {"enable": True, "state": "RUNNING", "id": 1}
        self.responses = {
            "pool.dataset.query": [{
                "mountpoint": self.share["path"], "type": "FILESYSTEM", "locked": False,
            }],
            "sharing.nfs.query": [{**self.share, "id": 12}],
            "nfs.config": self.nfs,
        }
        self.appliance.call.side_effect = self.responses.__getitem__

    def test_matching_policy_is_a_noop(self):
        self.assertEqual(truenas_nfs.plan(self.appliance, self.policy), [])

    def test_unrestricted_and_external_clients_are_refused_before_api_calls(self):
        for hosts in ([], ["198.51.100.31"]):
            with self.subTest(hosts=hosts):
                self.share["hosts"] = hosts
                with self.assertRaisesRegex(ValueError, "lab clients|isolated lab"):
                    truenas_nfs.plan(self.appliance, self.policy)
        self.appliance.call.assert_not_called()

    def test_new_and_changed_exports_plan_distinct_operations(self):
        self.responses["sharing.nfs.query"] = []
        self.assertEqual(truenas_nfs.plan(self.appliance, self.policy),
                         [("sharing.nfs.create", [self.share])])
        self.responses["sharing.nfs.query"] = [{**self.share, "id": 12, "ro": True}]
        self.assertEqual(truenas_nfs.plan(self.appliance, self.policy),
                         [("sharing.nfs.update", [12, self.share])])

    def test_explicit_root_mapping_requires_opt_in(self):
        self.share["maproot_user"] = "root"
        self.responses["sharing.nfs.query"] = []
        with self.assertRaisesRegex(ValueError, "approved lab policy"):
            truenas_nfs.plan(self.appliance, self.policy)
        self.appliance.call.assert_not_called()
        self.policy["allow_explicit_id_mappings"] = True
        self.assertEqual(truenas_nfs.plan(self.appliance, self.policy),
                         [("sharing.nfs.create", [self.share])])
