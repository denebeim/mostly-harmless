from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import pbs_service


class PBSServiceTests(unittest.TestCase):
    def setUp(self):
        self.mount = Path("/mnt/datastore-lab")
        self.uuid = "11111111-2222-3333-4444-555555555555"
        self.profile = {
            "hostname": "pbs.example.invalid",
            "machine_id": "0" * 32,
            "tls_sha256": "0" * 64,
            "mount": str(self.mount),
            "device_by_id": "/dev/disk/by-id/virtio-synthetic-part1",
            "filesystem_uuid": self.uuid,
            "filesystem_type": "ext4",
            "minimum_free_bytes": 1024,
            "datastore": "magrathea-test",
        }
        self.filesystem = {
            "target": str(self.mount), "uuid": self.uuid, "fstype": "ext4",
            "maj:min": "8:17", "fsroot": "/", "source": "/dev/sdb1", "options": "rw",
        }

    def test_refuses_wrong_filesystem_and_root_fallback(self):
        for changes in ({"target": "/"}, {"uuid": "wrong"}, {"maj:min": "8:1"},
                        {"fsroot": "/subdir"}, {"options": "ro"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                pbs_service.check_mount(
                    self.filesystem | changes, {"maj:min": "8:1"},
                    self.mount, self.uuid, "ext4",
                )

    @patch.object(pbs_service, "manager")
    @patch.object(pbs_service, "inspect", side_effect=ValueError("PBS machine ID does not match"))
    def test_refuses_wrong_identity_before_writes(self, _inspect, manager):
        with self.assertRaisesRegex(ValueError, "machine ID"):
            pbs_service.reconcile(self.profile, True)
        manager.assert_not_called()

    @patch.object(pbs_service, "manager")
    @patch.object(pbs_service, "inspect")
    def test_plan_create_and_converged_apply(self, inspect, manager):
        path = self.mount / self.profile["datastore"]
        inspect.return_value = (path, None)
        pbs_service.reconcile(self.profile, False)
        manager.assert_not_called()
        pbs_service.reconcile(self.profile, True)
        manager.assert_called_once_with(
            "datastore", "create", "magrathea-test", str(path), "--verify-new", "true",
        )
        manager.reset_mock()
        inspect.return_value = (path, {"verify-new": True})
        pbs_service.reconcile(self.profile, True)
        manager.assert_not_called()

    @patch.object(pbs_service, "manager_json")
    def test_rejects_broad_effective_backup_rights(self, manager_json):
        manager_json.return_value = {"/datastore": {"Datastore.Backup": True}}
        with self.assertRaisesRegex(ValueError, "outside"):
            pbs_service.backup_permissions("lab@pbs!client", "/datastore/magrathea-test")

    @patch.object(pbs_service, "manager_json")
    def test_returns_missing_grants_for_precreated_identity(self, manager_json):
        manager_json.side_effect = [
            [{"userid": "lab@pbs"}], [{"tokenid": "lab@pbs!client"}], [], {}, {},
        ]
        path, grants = pbs_service.missing_backup_grants("lab@pbs!client", "magrathea-test")
        self.assertEqual(path, "/datastore/magrathea-test")
        self.assertEqual(grants, ["lab@pbs", "lab@pbs!client"])
