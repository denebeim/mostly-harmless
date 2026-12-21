import io
import json
import sys
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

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

    def test_check_normalizes_order_and_allows_existing_legacy_rules(self):
        existing = dict(self.share, hosts=[], maproot_user="root",
                        security=["SYS", "KRB5"], comment="{{ literal data }}")
        other = dict(existing, path="/mnt/tank/other")
        expected = dict(self.policy, version="SCALE-fixture", shares=[other, existing])
        live = dict(expected, shares=[dict(existing, security=["KRB5", "SYS"]), other])
        report = self.check_policy(expected, live)
        self.assertEqual(report["drift_count"], 0)

    def test_check_reports_drift_without_identifiers_or_values(self):
        baseline = dict(self.policy, version="SCALE-fixture", shares=[
            self.share, dict(self.share, path="/mnt/tank/missing"),
        ])
        live = dict(baseline, running=False, nfs=dict(self.nfs, servers=5), shares=[
            dict(self.share, ro=True), dict(self.share, path="/mnt/tank/added"),
        ])
        report = self.check_policy(baseline, live)
        self.assertEqual(report, {
            "drift_count": 5, "nfs_settings": ["servers"], "service_flags": ["running"],
            "exports": {"added": 1, "missing": 1, "changed": 1},
        })

    def test_check_refuses_duplicate_policy_before_contacting_target(self):
        baseline = dict(self.policy, version="SCALE-fixture",
                        shares=[self.share, self.share])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check_policy(baseline, baseline, expect_capture=False)

    def test_check_refuses_apply_before_capture_or_reconcile(self):
        args = io.StringIO(json.dumps({"operation": "check", "apply": True}))
        with (patch.object(sys, "stdin", args), patch.object(truenas_nfs, "capture") as capture,
              patch.object(truenas_nfs, "reconcile") as reconcile):
            with self.assertRaisesRegex(ValueError, "cannot apply"):
                truenas_nfs.main()
        capture.assert_not_called()
        reconcile.assert_not_called()

    def test_capture_refuses_transitional_service_state(self):
        source = {"proxmox_node": "node", "vm_uuid": "fixture", "version": "SCALE-fixture"}
        self.appliance.remote.return_value = "node"
        self.appliance.guest.return_value = "fixture"
        self.appliance.call.side_effect = None
        self.appliance.call.return_value = source["version"]
        self.appliance.find.return_value = {"state": "STARTING"}
        with (patch.object(truenas_nfs, "Middleware", return_value=self.appliance),
              patch.object(truenas_nfs, "appliance_lock", return_value=nullcontext())):
            with self.assertRaisesRegex(ValueError, "Unexpected NFS service state"):
                truenas_nfs.capture(source)
        self.appliance.call.assert_called_once_with("system.version")

    def check_policy(self, expected, live, expect_capture=True):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"
            path.write_text(json.dumps({"truenas_nfs_policy": expected}), encoding="utf-8")
            profile = {"version": expected["version"]}
            with (patch.object(truenas_nfs, "capture", return_value=live) as capture,
                  patch.object(truenas_nfs, "reconcile") as reconcile):
                try:
                    return truenas_nfs.check_policy(profile, path)
                finally:
                    if expect_capture:
                        capture.assert_called_once_with(profile)
                    else:
                        capture.assert_not_called()
                    reconcile.assert_not_called()
