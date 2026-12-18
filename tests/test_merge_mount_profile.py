import re
import unittest
from pathlib import Path

import jinja2
import yaml


ROOT = Path(__file__).resolve().parents[1]


class MergeMountProfileTests(unittest.TestCase):
    def test_gateway_profile_declares_host_vm_id_destination_and_filesystems(self):
        plays = yaml.safe_load((ROOT / "media_gateway.yaml").read_text(encoding="utf-8"))
        self.assertEqual(len(plays), 2)
        preflight = plays[0]
        self.assertEqual(preflight["hosts"], "localhost")
        self.assertIn("merge_mount_target in hostvars", preflight["tasks"][0]["ansible.builtin.assert"]["that"])

        play = plays[1]
        self.assertEqual(play["hosts"], "{{ merge_mount_target }}")
        self.assertEqual(play["vars"]["merge_mount_target"], "torrent")
        self.assertEqual(
            preflight["vars"]["merge_mount_target"], play["vars"]["merge_mount_target"]
        )
        self.assertEqual(play["vars"]["merge_mount_proxmox_vmid"], 301)
        self.assertEqual(play["vars"]["merge_mount_destination"], "/srv/media/video")

        filesystems = play["vars"]["merge_mount_filesystems"]
        self.assertGreaterEqual(len(filesystems), 2)
        mountpoints = [filesystem["mountpoint"] for filesystem in filesystems]
        self.assertEqual(len(set(mountpoints)), len(filesystems))
        for filesystem in filesystems:
            with self.subTest(filesystem=filesystem):
                self.assertTrue(filesystem["mountpoint"].startswith("/srv/"))
                self.assertRegex(filesystem["device"], r"^192\.168\.42\.\d+:/")
                self.assertIn(filesystem["nfs_version"], {"4.0", "4.1", "4.2"})

    def test_ipa_profile_changes_only_the_video_key_in_auto_media(self):
        plays = yaml.safe_load((ROOT / "ipa_media_gateway.yaml").read_text(encoding="utf-8"))
        policy = plays[0]["vars"]["ipa_policy"]
        media_map = policy["automount"]["default"]["auto.media"]
        self.assertEqual(set(media_map), {"video"})
        self.assertEqual(
            media_map["video"],
            "-fstype=nfs,vers=4.2,rw,hard arr.local.deepthot.org:/",
        )
        self.assertEqual(
            plays[0]["vars"]["ipa_policy"]["ca_file"],
            "{{ ipa_ca_file | default('/etc/ipa/ca.crt') }}",
        )

        policy_plays = yaml.safe_load((ROOT / "ipa_policy.yaml").read_text(encoding="utf-8"))
        tasks = policy_plays[0]["tasks"]
        ca_check = next(task for task in tasks if task["name"] == "Check the controller's IPA CA certificate")
        self.assertEqual(ca_check["ansible.builtin.stat"]["path"], "{{ ipa_policy.ca_file }}")
        ca_assert = next(task for task in tasks if task["name"] == "Require a regular IPA CA certificate on the controller")
        self.assertIn("ipa_policy_ca_file.stat.exists", ca_assert["ansible.builtin.assert"]["that"])
        self.assertIn("ipa_policy_ca_file.stat.isreg", ca_assert["ansible.builtin.assert"]["that"])

    def test_role_installs_pinned_package_and_derives_union_from_branch_list(self):
        defaults = yaml.safe_load(
            (ROOT / "roles/machines/merge_mount/defaults/main.yml").read_text(encoding="utf-8")
        )
        self.assertEqual(defaults["merge_mount_mergerfs_version"], "2.42.0")
        package_url = jinja2.Environment().from_string(
            defaults["merge_mount_mergerfs_package_url"]
        ).render(defaults)
        self.assertEqual(
            package_url,
            "https://github.com/trapexit/mergerfs/releases/download/2.42.0/"
            "mergerfs_2.42.0.ubuntu-jammy_amd64.deb",
        )
        self.assertRegex(
            defaults["merge_mount_mergerfs_package_checksum"],
            r"^sha256:[0-9a-f]{64}$",
        )

        tasks = yaml.safe_load(
            (ROOT / "roles/machines/merge_mount/tasks/main.yml").read_text(encoding="utf-8")
        )
        validation = tasks[0]["ansible.builtin.assert"]["that"]
        self.assertIn("merge_mount_filesystems | length >= 2", validation)
        self.assertIn("proxmox_vmid", " ".join(validation))
        self.assertEqual(defaults["merge_mount_target"], "")
        self.assertEqual(defaults["merge_mount_destination"], "")
        self.assertEqual(defaults["merge_mount_filesystems"], [])
        self.assertEqual(defaults["merge_mount_export_file"], "/etc/exports.d/merge-mount.exports")
        self.assertIn("export-support=true", defaults["merge_mount_union_options"])
        self.assertIn("x-systemd.automount", defaults["merge_mount_union_options"])

        packages = next(task for task in tasks if task["name"] == "Install NFS utilities")
        self.assertEqual(
            set(packages["ansible.builtin.apt"]["name"]),
            {"nfs-common", "nfs-kernel-server"},
        )
        union = next(task for task in tasks if task["name"] == "Mount the mergerfs union")
        self.assertIn("map(attribute='mountpoint')", union["ansible.posix.mount"]["src"])
        self.assertIn("map(attribute='mountpoint')", union["ansible.posix.mount"]["opts"])
        self.assertNotIn("/srv/san/video", defaults["merge_mount_union_options"])
        self.assertNotIn("/srv/san2/video", defaults["merge_mount_union_options"])
        export = next(task for task in tasks if task["name"] == "Export the mergerfs union to its clients")
        self.assertEqual(export["ansible.builtin.template"]["dest"], "{{ merge_mount_export_file }}")

        environment = jinja2.Environment()
        environment.filters["regex_replace"] = lambda value, pattern, replacement: re.sub(
            pattern, replacement, value
        )
        context = {
            "merge_mount_union_options": ["rw", "allow_other"],
            "merge_mount_filesystems": [
                {"mountpoint": "/srv/first"},
                {"mountpoint": "/srv/second"},
                {"mountpoint": "/srv/third"},
            ],
        }
        source = environment.from_string(union["ansible.posix.mount"]["src"]).render(context)
        options = environment.from_string(
            union["ansible.posix.mount"]["opts"]
        ).render(context)
        self.assertEqual(source, "/srv/first:/srv/second:/srv/third")
        self.assertEqual(
            options.strip(),
            "rw,allow_other,x-systemd.requires=/srv/first,x-systemd.requires=/srv/second,"
            "x-systemd.requires=/srv/third",
        )

        export_template = jinja2.Environment().from_string(
            (ROOT / "roles/machines/merge_mount/templates/exports.conf.j2").read_text(
                encoding="utf-8"
            )
        )
        exports = export_template.render(
            merge_mount_destination="/srv/union",
            merge_mount_clients=["192.0.2.10", "192.0.2.11"],
            merge_mount_export_options="rw,sync,root_squash",
        )
        self.assertEqual(
            [
                line
                for line in exports.splitlines()
                if line.strip() and not line.lstrip().startswith("#")
            ],
            [
                "/srv/union 192.0.2.10(rw,sync,root_squash)",
                "/srv/union 192.0.2.11(rw,sync,root_squash)",
            ],
        )

        reconcile = next(task for task in tasks if task["name"] == "Reconcile NFS exports")
        self.assertEqual(reconcile["ansible.builtin.command"], "exportfs -ra")
        self.assertFalse(reconcile["changed_when"])


if __name__ == "__main__":
    unittest.main()
