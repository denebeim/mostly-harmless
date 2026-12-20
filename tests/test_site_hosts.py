import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_site_hosts import validate, validate_domains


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

    def test_domain_components(self):
        data = '{"site_parent_domain":"example.org","site_local_label":"lan"}'
        validate_domains(data)
        for invalid in ("{}", "null", data.replace("lan", "lan.example.org"),
                        data.replace("example.org", "a..b"), data.replace("lan", "~lan")):
            with self.assertRaises(ValueError):
                validate_domains(invalid)
