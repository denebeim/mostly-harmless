import unittest
from pathlib import Path
import jinja2


class ServicesTemplatesTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.bind_templates = self.root / "roles/services/bind9/templates"
        self.kea_templates = self.root / "roles/services/kea/templates"

    def test_bind9_forward_and_reverse_rendering(self):
        env = jinja2.Environment(loader=jinja2.FileSystemLoader(str(self.bind_templates)))
        forward_tmpl = env.get_template("forward.j2")
        import re
        env.filters["regex_escape"] = re.escape
        env.tests["match"] = lambda val, pattern: bool(re.match(pattern, str(val)))
        reverse_tmpl = env.get_template("reverse.j2")
        conf_tmpl = env.get_template("named.conf.local.j2")

        context = {
            "bind9_domain_name": "local.example.org",
            "bind9_ddns_key_name": "kea-ddns-key",
            "site_lan_prefix": "192.0.2.",
            "site_iot_prefix": "198.51.100.",
            "site_lan_reverse": "2.0.192",
            "site_iot_reverse": "100.51.198",
            "isc_hosts_list": [
                {"name": "router", "ip": "192.0.2.1", "mac": "02:00:00:00:00:01"},
                {"name": "services", "ip": "192.0.2.2", "mac": "02:00:00:00:00:02"},
                {"name": "sensor", "ip": "198.51.100.10", "mac": "02:00:00:00:00:03"},
            ],
        }

        rendered_forward = forward_tmpl.render(context)
        self.assertIn("services.local.example.org.", rendered_forward)
        self.assertIn("router    IN  A   192.0.2.1", rendered_forward)
        self.assertIn("services    IN  A   192.0.2.2", rendered_forward)

        rendered_lan_rev = reverse_tmpl.render({**context, "item": {"prefix": "192.0.2."}})
        self.assertIn("1    IN  PTR router.local.example.org.", rendered_lan_rev)
        self.assertIn("2    IN  PTR services.local.example.org.", rendered_lan_rev)
        self.assertNotIn("sensor", rendered_lan_rev)

        rendered_iot_rev = reverse_tmpl.render({**context, "item": {"prefix": "198.51.100."}})
        self.assertIn("10    IN  PTR sensor.local.example.org.", rendered_iot_rev)
        self.assertNotIn("router", rendered_iot_rev)

        rendered_conf = conf_tmpl.render(context)
        self.assertIn('zone "local.example.org"', rendered_conf)
        self.assertIn('zone "2.0.192.in-addr.arpa"', rendered_conf)
        self.assertIn('zone "100.51.198.in-addr.arpa"', rendered_conf)

    def test_kea_dhcp_ddns_rendering(self):
        env = jinja2.Environment(loader=jinja2.FileSystemLoader(str(self.kea_templates)))
        tmpl = env.get_template("kea-dhcp-ddns.conf.j2")

        context = {
            "kea_ddns_ip": "127.0.0.1",
            "kea_ddns_port": 53001,
            "kea_domain_name": "local.example.org",
            "kea_ddns_key_name": "kea-ddns-key",
            "kea_ddns_key_secret": "testsecret==",
            "kea_ddns_dns_port": 53,
            "site_lan_reverse": "2.0.192",
            "site_iot_reverse": "100.51.198",
        }

        rendered = tmpl.render(context)
        self.assertIn('"name": "2.0.192.in-addr.arpa."', rendered)
        self.assertIn('"name": "100.51.198.in-addr.arpa."', rendered)
        self.assertIn('"name": "local.example.org."', rendered)
