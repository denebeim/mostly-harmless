import re
import unittest
from pathlib import Path

import jinja2
import yaml


ROOT = Path(__file__).resolve().parents[1]


class MergeMountProfileTests(unittest.TestCase):
    def test_gateway_profile_names_one_host_and_declares_unique_branches(self):
        plays = yaml.safe_load((ROOT / "media_gateway.yaml").read_text(encoding="utf-8"))
        self.assertEqual(len(plays), 1)
        play = plays[0]
        self.assertEqual(play["hosts"], "{{ merge_mount_target }}")
        self.assertEqual(play["vars"]["merge_mount_target"], "torrent")

        branches = play["vars"]["merge_mount_branches"]
        self.assertGreaterEqual(len(branches), 2)
        self.assertEqual(len({branch["path"] for branch in branches}), len(branches))
        for branch in branches:
            with self.subTest(branch=branch):
                self.assertTrue(branch["path"].startswith("/srv/"))
                self.assertRegex(branch["source"], r"^192\.168\.42\.\d+:/")
                self.assertIn(branch["version"], {"4.0", "4.1", "4.2"})

    def test_ipa_profile_changes_only_the_video_key_in_auto_media(self):
        plays = yaml.safe_load((ROOT / "ipa_media_gateway.yaml").read_text(encoding="utf-8"))
        policy = plays[0]["vars"]["ipa_policy"]
        media_map = policy["automount"]["default"]["auto.media"]
        self.assertEqual(set(media_map), {"video"})
        self.assertEqual(
            media_map["video"],
            "-fstype=nfs,vers=4.2,rw,hard arr.local.deepthot.org:/",
        )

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
        self.assertIn("merge_mount_branches | length >= 2", validation)

        packages = next(task for task in tasks if task["name"] == "Install NFS utilities")
        self.assertEqual(
            set(packages["ansible.builtin.apt"]["name"]),
            {"nfs-common", "nfs-kernel-server"},
        )
        union = next(task for task in tasks if task["name"] == "Mount the mergerfs union")
        self.assertIn("map(attribute='path')", union["ansible.posix.mount"]["src"])
        self.assertIn("map(attribute='path')", union["ansible.posix.mount"]["opts"])
        self.assertNotIn("/srv/san/video", defaults["merge_mount_union_options"])
        self.assertNotIn("/srv/san2/video", defaults["merge_mount_union_options"])

        environment = jinja2.Environment()
        environment.filters["regex_replace"] = lambda value, pattern, replacement: re.sub(
            pattern, replacement, value
        )
        context = {
            "merge_mount_union_options": ["rw", "allow_other"],
            "merge_mount_branches": [
                {"path": "/srv/first"},
                {"path": "/srv/second"},
                {"path": "/srv/third"},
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


if __name__ == "__main__":
    unittest.main()
