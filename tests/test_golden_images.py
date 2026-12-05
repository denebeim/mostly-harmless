"""Regression checks for catalogue selection, checksum parsing and VM ownership."""
import importlib.util
import json
from pathlib import Path, Path as RealPath
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "scripts"))
import golden_images as images
import golden_proxmox as proxmox
import golden_accept as accept
import golden_releases as releases
import golden_refresh as refresh
import golden_prepare as prepare
import golden_dispatch as dispatch
import golden_repack as repack
import tempfile
import subprocess


class GoldenImageTests(unittest.TestCase):
    def test_repack_preserves_separate_boot_capacity_and_root_growth(self):
        filesystems=[{"point":"/"}, {"point":"/boot/efi","bytes":200*repack.MIB},
                     {"point":"/boot","bytes":1024*repack.MIB}]
        layout=repack.partition_layout(filesystems,4*1024**3)
        self.assertEqual((layout["/boot"][1]-layout["/boot"][0]+1)*512,1024*repack.MIB)
        self.assertGreater(layout["/"][0],layout["/boot"][1])
        self.assertGreater(layout["/boot"][0],layout["/boot/efi"][1])

    def test_repack_does_not_invent_or_remove_boot_to_fit(self):
        filesystems=[{"point":"/"}, {"point":"/boot/efi","bytes":200*repack.MIB}]
        self.assertNotIn("/boot",repack.partition_layout(filesystems,2*1024**3))
        filesystems.append({"point":"/boot","bytes":1800*repack.MIB})
        with self.assertRaisesRegex(ValueError,"separate /boot"):
            repack.partition_layout(filesystems,2*1024**3)

    def test_occupied_template_fails_before_reading_image_or_mutating(self):
        with mock.patch.object(proxmox,"config",return_value={"name":"existing"}):
            with mock.patch.object(proxmox,"call") as call:
                with self.assertRaisesRegex(ValueError,"Template ID already exists"):
                    proxmox.main({"action":"template","key":"debian-13","vmid":201200})
                call.assert_not_called()

    def test_checksum_exact_filename(self):
        sha="a"*64
        text=sha+"  image.qcow2.old\n"+"b"*64+" *image.qcow2\n"
        self.assertEqual(images.checksum_for(text,"image.qcow2"),("sha256","b"*64))
        with self.assertRaises(ValueError):
            images.checksum_for(text,"missing.qcow2")

    def test_rocky_checksum_format(self):
        self.assertEqual(images.checksum_for("SHA256 (rocky.qcow2) = "+"c"*64,"rocky.qcow2"),("sha256","c"*64))

    def test_sha512_and_relative_name(self):
        self.assertEqual(images.checksum_for("d"*128+"  ./debian.qcow2","debian.qcow2"),("sha512","d"*128))

    def test_catalogue_ids_are_unique_and_sources_https(self):
        catalog=json.loads((ROOT/"images/catalog.json").read_text())
        self.assertEqual(len(images.selected(catalog,[])),5)
        self.assertEqual(len({x["template_id"] for x in catalog["images"]}),5)
        self.assertTrue(all(x["url"].startswith("https://") for x in catalog["images"]))

    def test_retired_release_requires_explicit_override(self):
        catalog={"images":[{"key":"old","template_id":12345,"active":False}]}
        self.assertEqual(images.selected(catalog,[]),[])
        self.assertEqual(images.selected(catalog,["old"]),[])
        self.assertEqual(len(images.selected(catalog,["old"],True)),1)

    def test_unknown_release_and_duplicate_ids_fail(self):
        c={"images":[{"key":"one","template_id":12345,"active":True}]}
        with self.assertRaises(ValueError):images.selected(c,["typo"])
        c["images"].append({"key":"two","template_id":12345,"active":True})
        with self.assertRaises(ValueError):images.selected(c,[])

    def test_unowned_vm_cannot_be_deleted(self):
        with mock.patch.object(proxmox,"config",return_value={"description":"{}"}):
            with mock.patch.object(proxmox,"call") as call:
                with self.assertRaises(ValueError):
                    proxmox.main({"action":"delete","key":"ubuntu-26-04","vmid":81000})
                call.assert_not_called()

    def test_wrong_release_cannot_be_deleted(self):
        description=json.dumps({"owner":proxmox.MARKER,"kind":"test","key":"debian-13"})
        with mock.patch.object(proxmox,"config",return_value={"description":description}):
            with mock.patch.object(proxmox,"call") as call:
                with self.assertRaises(ValueError):
                    proxmox.main({"action":"delete","key":"ubuntu-26-04","vmid":81000})
                call.assert_not_called()

    def test_template_cannot_be_deleted_as_test(self):
        description=json.dumps({"owner":proxmox.MARKER,"kind":"template","key":"ubuntu-26-04"})
        with mock.patch.object(proxmox,"config",return_value={"description":description}):
            with self.assertRaises(ValueError):
                proxmox.main({"action":"delete","key":"ubuntu-26-04","vmid":1000})

    def test_production_id_range_is_rejected(self):
        with mock.patch.object(proxmox,"call") as call:
            with self.assertRaises(ValueError):
                proxmox.main({"action":"delete","key":"ubuntu-26-04","vmid":314})
            call.assert_not_called()


    def test_encoded_proxmox_description_is_decoded(self):
        result=subprocess.CompletedProcess([],0,'description: %7B%22owner%22%3A%22deepthot-golden-v1%22%7D\n','')
        with mock.patch.object(proxmox,"call",return_value=result):
            self.assertEqual(json.loads(proxmox.config(1000)["description"])["owner"],proxmox.MARKER)

    def test_config_error_is_not_treated_as_absent_vm(self):
        with mock.patch.object(proxmox,"call",return_value=subprocess.CompletedProcess([],1,'','permission denied')):
            with self.assertRaises(RuntimeError):proxmox.config(1000)

    def test_cloud_init_deprecation_is_recorded_but_real_errors_fail(self):
        for warnings,errors,allowed in [({"DEPRECATED":["user is deprecated"]},[],True),
                                       ({"WARNING":["network failure"]},[],False),
                                       ({},["module failed"],False)]:
            reply={"exitcode":2,"out-data":json.dumps({"status":"done","errors":errors,"recoverable_errors":warnings})}
            with mock.patch.object(accept,"execute",return_value=reply):
                if allowed:self.assertEqual(accept.cloud_status({}, {"key":"x"},1000,wait=True)["status"],"done")
                else:
                    with self.assertRaises(RuntimeError):accept.cloud_status({}, {"key":"x"},1000,wait=True)

    def test_resume_finishes_candidate_cleanup_before_publication(self):
        with tempfile.TemporaryDirectory() as directory:
            state=Path(directory);(state/"x").mkdir();path=state/"x"/"manifest.json"
            original={"status":"promoted-awaiting-cleanup","candidate_template_id":201000}
            path.write_text(json.dumps(original))
            with mock.patch.object(refresh,"remote",side_effect=RuntimeError("offline")):
                with self.assertRaises(RuntimeError):refresh.refresh({"key":"x","template_id":1000},{},state,True)
            self.assertEqual(json.loads(path.read_text()),original)
            with mock.patch.object(refresh,"remote",return_value={"status":"candidate-already-removed"}):
                refresh.refresh({"key":"x","template_id":1000},{},state,True)
            self.assertEqual(json.loads(path.read_text()),{"status":"published"})

    def test_release_parsers_reject_nonstable_and_choose_latest_lts(self):
        data="Version: 24.04.3 LTS\nDist: noble\nSupported: 1\n\nVersion: 26.04 LTS\nDist: resolute\nSupported: 1\n\nVersion: 26.10\nDist: next\nSupported: 1"
        self.assertEqual(releases.ubuntu_releases(data),[(26,"resolute"),(24,"noble")])
        self.assertEqual(releases.rocky_releases('<a href="8/">8</a><a href="10/">10</a><a href="9/">9</a>'),[10,9])
        with self.assertRaises(ValueError):releases.debian_release("Origin: Debian\nSuite: testing\nVersion: 14\nCodename: forky")

    def test_discovery_freezes_old_release_and_preserves_pinned_keys(self):
        catalog=json.loads((ROOT/"images/catalog.json").read_text())
        catalog["images"].append({"key":"ubuntu-22-04","template_id":1002,"active":True})
        def metadata(url):
            if "ubuntu.com" in url:return "Version: 26.04 LTS\nDist: resolute\nSupported: 1\n\nVersion: 24.04 LTS\nDist: noble\nSupported: 1"
            if "rockylinux.org" in url:return '<a href="10/">10</a><a href="9/">9</a>'
            return "Origin: Debian\nSuite: stable\nVersion: 13.8\nCodename: trixie"
        with mock.patch.object(releases,"text",side_effect=metadata):result=releases.discover(catalog)
        entries={x["key"]:x for x in result["images"]}
        self.assertFalse(entries["ubuntu-22-04"]["active"])
        self.assertTrue(entries["rocky-10"]["signing_fingerprint"])
        self.assertTrue(catalog["images"][-1]["active"])


    def test_uuid_fstab_normalizer_uses_filesystem_identity(self):
        code=prepare.UUID_FSTAB.split("\n",1)[1].rsplit("UUIDPY",1)[0]
        source="# keep comment\nLABEL=root / ext4 defaults 0 1\nUUID=efi-id /boot/efi vfat defaults 0 1\nnone /tmp tmpfs defaults 0 0\n"
        fstab=mock.Mock();fstab.read_text.return_value=source
        def command(args,**kwargs):
            value="/dev/sda1" if args[0]=="findfs" else ("root-id" if args[-1]=="/dev/sda1" else "efi-id")
            if args[0]=="findfs" and args[1]=="UUID=efi-id":value="/dev/sda15"
            return subprocess.CompletedProcess(args,0,value+"\n","")
        with mock.patch("pathlib.Path",return_value=fstab),mock.patch("subprocess.run",side_effect=command):
            exec(compile(code,"uuid_fstab","exec"),{})
        value=fstab.write_text.call_args.args[0]
        self.assertIn("UUID=root-id\t/\text4",value)
        self.assertIn("UUID=efi-id\t/boot/efi",value)
        self.assertIn("none /tmp tmpfs defaults 0 0",value)
        self.assertTrue(value.startswith("# keep comment"))


    def test_publisher_registry_prevents_reusing_distribution_slots(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/"catalog.json").write_text((ROOT/"images/catalog.json").read_text())
            with mock.patch.object(dispatch,"Path",side_effect=lambda name:root/RealPath(name).name):
                self.assertEqual(dispatch.identity("ubuntu-26-04"),1000)
                with self.assertRaises(ValueError):dispatch.identity("ubuntu-28-04",1000)
                with self.assertRaises(ValueError):dispatch.identity("rocky-11",1002)
                self.assertEqual(dispatch.identity("ubuntu-28-04",1002),1002)
                self.assertEqual(dispatch.identity("ubuntu-28-04"),1002)


    def test_ssh_host_key_must_match_controlled_console(self):
        with tempfile.TemporaryDirectory() as directory:
            scanned=subprocess.CompletedProcess([],0,"192.168.42.200 ssh-ed25519 AAAA\n","")
            with mock.patch.object(accept,"remote",return_value={"keys":["ssh-ed25519 AAAA"]}),mock.patch.object(accept.subprocess,"run",return_value=scanned):
                accept.prepare_ssh({}, {"key":"test"},81000,"192.168.42.200",Path(directory)/"key",Path(directory))
            self.assertIn("StrictHostKeyChecking=yes",accept.SSH_SESSIONS.pop(81000))
            with mock.patch.object(accept,"remote",return_value={"keys":["ssh-ed25519 DIFFERENT"]}),mock.patch.object(accept.subprocess,"run",return_value=scanned),mock.patch.object(accept.time,"monotonic",side_effect=[0,0,999]),mock.patch.object(accept.time,"sleep"):
                with self.assertRaises(TimeoutError):
                    accept.prepare_ssh({}, {"key":"test"},81000,"192.168.42.200",Path(directory)/"key",Path(directory))
            self.assertNotIn(81000,accept.SSH_SESSIONS)


if __name__=="__main__":
    unittest.main()
