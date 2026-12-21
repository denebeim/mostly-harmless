from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import pbs_service


class PBSServiceTests(unittest.TestCase):
    def setUp(self):
        self.mount = Path("/mnt/datastore-lab")
        self.uuid = "11111111-2222-3333-4444-555555555555"
        self.profile = {
            "mode": "lab",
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

    @patch.object(pbs_service, "create_datastore")
    @patch.object(pbs_service, "manager")
    @patch.object(pbs_service, "inspect")
    def test_plan_create_and_converged_apply(self, inspect, manager, create):
        path = self.mount / self.profile["datastore"]
        inspect.return_value = (path, None)
        pbs_service.reconcile(self.profile, False)
        manager.assert_not_called()
        pbs_service.reconcile(self.profile, True)
        create.assert_called_once_with(self.profile, self.mount, path)
        manager.assert_not_called()
        create.reset_mock()
        manager.reset_mock()
        inspect.return_value = (path, {"verify-new": True})
        pbs_service.reconcile(self.profile, True)
        manager.assert_not_called()
        create.assert_not_called()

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

    @patch.object(pbs_service, "manager_json")
    def test_converges_on_both_reported_token_acl_types(self, manager_json):
        for token_kind in ("user", "token"):
            user = "backup.user@pbs"
            token = f"{user}!client.one"
            path = "/datastore/magrathea-test"
            permissions = {path: {"Datastore.Backup": True}}
            scope = {"path": path, "roleid": "DatastoreBackup", "propagate": True}
            manager_json.side_effect = [
                [{"userid": user}], [{"tokenid": token}],
                [dict(scope, ugid_type="user", ugid=user), dict(scope, ugid_type=token_kind, ugid=token)],
                permissions, permissions,
            ]
            with self.subTest(token_kind=token_kind):
                pbs_service.validate(self.profile | {"backup_token": token})
                self.assertEqual(pbs_service.missing_backup_grants(token, "magrathea-test"), (path, []))

    @patch.object(pbs_service, "command")
    def test_reads_all_disk_ancestors(self, command):
        command.return_value = (
            '{"blockdevices":[{"maj:min":"253:0","type":"lvm"},'
            '{"maj:min":"8:17","type":"part"},{"maj:min":"8:16","type":"disk"},'
            '{"maj:min":"8:32","type":"disk"}]}'
        )
        self.assertEqual(pbs_service.backing_disks("253:0"), {"8:16", "8:32"})

    @patch.object(pbs_service, "backing_disks", side_effect=[{"8:0"}, {"8:0"}])
    @patch.object(pbs_service, "filesystem")
    @patch.object(Path, "stat")
    def test_refuses_partitions_with_the_same_ancestor(self, device, filesystem, _disks):
        device.return_value.st_mode = pbs_service.stat.S_IFBLK
        device.return_value.st_rdev = pbs_service.os.makedev(8, 17)
        filesystem.side_effect = [self.filesystem, {"maj:min": "8:1"}]
        with self.assertRaisesRegex(ValueError, "share a backing disk"):
            pbs_service.verify_backing(self.profile, self.mount)

    @patch.object(pbs_service, "manager")
    @patch.object(pbs_service, "verify_backing", side_effect=ValueError("Datastore mount is absent"))
    @patch.object(pbs_service.os, "close")
    @patch.object(pbs_service.os, "open", return_value=3)
    def test_rechecks_mount_before_create(self, _open, close, _backing, manager):
        with self.assertRaisesRegex(ValueError, "mount is absent"):
            pbs_service.create_datastore(self.profile, self.mount, self.mount / "new")
        manager.assert_not_called()
        close.assert_called_once_with(3)

    @patch.object(pbs_service.subprocess, "run")
    def test_command_passes_profile_arguments_without_shell(self, run):
        run.return_value.returncode = 0
        pbs_service.manager("datastore", "create", "store", "/mnt/my backups/store")
        self.assertEqual(run.call_args.args[0][-1], "/mnt/my backups/store")
        self.assertFalse(run.call_args.kwargs["shell"])

    @patch.object(pbs_service, "inspect")
    def test_apply_requires_explicit_lab_mode_before_target_inspection(self, inspect):
        with self.assertRaisesRegex(ValueError, "explicit lab profile"):
            pbs_service.reconcile(self.profile | {"mode": "existing"}, True)
        inspect.assert_not_called()
