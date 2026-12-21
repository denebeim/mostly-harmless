import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_site_hosts import validate, validate_domains, validate_subnets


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

    def test_subnet_references_and_pool_bounds(self):
        hosts = (self.header + "services,192.0.2.2,,true,lab\n"
                 + "gateway,192.0.2.1,,true,lab\n")
        networks = {
            "lan": {
                "subnet": "192.0.2.0/24",
                "router_host": "gateway",
                "pools": {"user": [20, 30], "vm": [40, 50]},
            },
            "iot": {
                "subnet": "198.51.100.0/24",
                "router_offset": 1,
                "pools": {"iot": [20, 30]},
            },
        }
        data = json.dumps({"site_networks": networks})
        validate_subnets(data, hosts)
        for before, after in (("gateway", "missing"), ("/24", "/23"),
                              ("198.51.100", "192.0.2"), ("40", "30"),
                              ("50", "255"), ("50", "35")):
            with self.subTest(after=after), self.assertRaises(ValueError):
                validate_subnets(data.replace(before, after), hosts)
