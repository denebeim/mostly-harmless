import json
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "scripts"), *sys.path]):
    from truenas_appliance import Builder, SHA256, VERSION


class ApplianceStages(TestCase):
    def setUp(self):
        self.p = dict(mode="lab", proxmox_host="host.test", proxmox_node="host",
                      name="test-nas", vmid=650, vm_uuid="42c0c5b7-9f22-41f0-985b-4414682eea9a",
                      version=VERSION, bridge="vmbr73", mac="02:00:00:00:00:41",
                      lab_network="192.168.50.0/24", address="192.168.50.41",
                      bootstrap_server="192.0.2.1", bootstrap_storage="lab",
                      bootstrap_mount="/mnt/pve/lab", bootstrap_source="nas:/lab",
                      disk_serials={"scsi0": "BOOT", "scsi1": "D1", "scsi2": "D2"})
        self.b = Builder(self.p)
        self.b.remote = Mock(side_effect=self.remote)
        self.ports = []
        self.rows = []
        self.digest = SHA256

    def remote(self, *args):
        if args[0] == "ip":
            return json.dumps(self.ports if "master" in args else [{"addr_info": []}])
        if args[:2] == ("pvesm", "path"):
            if args[2].startswith("local:"):
                return f"/var/lib/vz/template/iso/{VERSION}-magrathea.iso"
            return "/mnt/pve/lab/images/650/vm-650-disk-0.raw"
        return {"hostname": "host", "test": "", "findmnt": json.dumps({"filesystems": [
            dict(source="nas:/lab", fstype="nfs4", options="rw,addr=192.0.2.1")]}),
                "pvesh": json.dumps(self.rows), "pvesm": "[]", "sh": "present",
                "sha256sum": self.digest, "qm": ""}[args[0]]

    def test_empty_lab_plan_has_no_writes(self):
        self.b.run("install", False)
        self.assertEqual(len(self.b.changes), 2)
        self.assertFalse(any(c.args[0] == "qm" for c in self.b.remote.call_args_list))

    def test_refuses_production(self):
        self.p["mode"] = "existing"
        for stage in ("verify", "install", "boot", "attach", "storage"):
            with self.assertRaises(ValueError):
                self.b.run(stage, True)
        self.b.remote.assert_not_called()

    def test_bad_digest(self):
        self.digest = "0" * 64
        with self.assertRaisesRegex(ValueError, "digest"):
            self.b.run("install", True)

    def test_foreign_bridge_member(self):
        self.ports = [{"ifname": "eno1"}]
        with self.assertRaisesRegex(ValueError, "bridge member"):
            self.b.run("install", True)

    def test_wrong_existing_vm(self):
        self.rows = [dict(vmid=650, node="host", type="qemu", status="stopped")]
        self.b.config = Mock(return_value=dict(name="other", smbios1="uuid=other"))
        with self.assertRaisesRegex(ValueError, "UUID"):
            self.b.run("boot", True)

    def test_boot_disk_only(self):
        self.b.config = Mock(return_value=dict(
            name="test-nas", smbios1="uuid=" + self.p["vm_uuid"],
            description="trueNAS-lab-650-" + self.p["vm_uuid"],
            net0="virtio=02:00:00:00:00:41,bridge=vmbr73",
            scsi0="lab:650/vm-650-disk-0.raw,serial=BOOT",
            ide2=f"local:iso/{VERSION}-magrathea.iso,media=cdrom"))
        self.b.run("install", True)
        writes = [c.args for c in self.b.remote.call_args_list if c.args[0] == "qm"]
        self.assertEqual([w[1] for w in writes], ["create", "start"])
        self.assertIn("--scsi0", writes[0])
        self.assertNotIn("--scsi1", writes[0])
        self.assertNotIn("--scsi2", writes[0])

    def test_network_rollback(self):
        self.b.guest = Mock(side_effect=[self.p["vm_uuid"], '[{"addr_info":[]}]'])
        self.b.call = Mock(side_effect=[VERSION, [{"serial": "BOOT", "name": "sda"}],
                                        ["sda"], [], False, [{"name": "ens18", "aliases": []}],
                                        None, None, None])
        self.b.apply = True
        with self.assertRaisesRegex(ValueError, "did not come up"):
            self.b.installed()
        self.b.call.assert_called_with("interface.rollback")
