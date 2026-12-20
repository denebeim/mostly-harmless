import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_site_hosts import validate


class SiteHosts(unittest.TestCase):
    header = "name,ip,mac,in_etc_hosts,zone_group\n"
    row = "sample,192.0.2.1,02:00:00:00:00:01,true,lab\n"

    def test_valid(self):
        validate(self.header + self.row + "second,192.0.2.2,,false,lab\n")

    def test_bad_input(self):
        for data in ("", self.header, self.row, self.header + self.row * 2,
                     self.header + self.row.replace("true", "unknown"),
                     self.header + self.row.replace("192", "999"),
                     self.header + self.row.replace("02:", "XX:")):
            with self.subTest(data=data), self.assertRaises(ValueError):
                validate(data)
