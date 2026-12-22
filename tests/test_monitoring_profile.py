import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time
import unittest

from jinja2 import Environment, StrictUndefined
import yaml

from inventory.proxmox import add_tag_groups
from scripts.generate_monitoring_targets import generate_targets

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "roles/monitoring_server"
EXPORTER = ROOT / "roles/machines/monitoring"
ENV = Environment(undefined=StrictUndefined)
PORTS = {"nodes": 19100, "cadvisor": 18080}
LAN = "192.0.2.0/24"


def guest(tags="monitoring", os="ubuntu", status="running", ip="192.0.2.5"):
    groups = {status: {"hosts": ["test"]}}
    add_tag_groups(groups, "test", tags)
    return dict(groups=list(groups), os=os, status=status, addresses=[ip, "198.51.100.2"])


def render(path, **variables):
    return ENV.from_string(path.read_text()).render(**variables)


class MonitoringProfileTests(unittest.TestCase):
    def test_tag_names_do_not_forge_running_or_duplicate_membership(self):
        groups = {}
        add_tag_groups(groups, "one", "running;docker;docker;")
        self.assertEqual(groups, {"tag_running": {"hosts": ["one"]},
                                  "tag_docker": {"hosts": ["one"]}})

    def test_lifecycle_and_dynamic_inventory_select_same_roles(self):
        tasks = yaml.safe_load((ROOT / "roles/proxmox/create_vm/tasks/main.yaml").read_text())
        add = next(t["ansible.builtin.add_host"] for t in tasks if "ansible.builtin.add_host" in t)
        env = Environment(undefined=StrictUndefined)
        env.filters["regex_replace"] = lambda value, pat, repl: re.sub(pat, repl, value)
        tags = ["gpu", "ollama", "hermes", "monitoring", "docker", "ipa"]
        transient = env.compile_expression(add["groups"][2:-2])(vm_created={"tags": tags})
        dynamic = guest(";".join(tags))["groups"]
        self.assertEqual(set(transient) - {"managed_vms"}, set(dynamic) - {"running"})
        for playbook in ("vm.yaml", "install_docker.yaml", "join_deepthot.yaml"):
            for role in yaml.safe_load((ROOT / playbook).read_text())[-1]["roles"]:
                select = env.compile_expression(role["when"])
                self.assertTrue(select(group_names=dynamic))
                self.assertFalse(select(group_names=tags))

    def test_only_supported_guests_and_corresponding_listeners(self):
        guests = {"new": guest("docker;monitoring"), "plain": guest(ip="192.0.2.6"),
                  "storage": guest(os="debian"), "home": guest(os="haos"),
                  "unknown": guest(os=""), "off": guest(status="stopped"),
                  "other": guest("docker")}
        plan = generate_targets(guests, LAN, PORTS)
        self.assertEqual(plan["hosts"], {"new": "192.0.2.5", "plain": "192.0.2.6"})
        defaults = yaml.safe_load((EXPORTER / "defaults/main.yaml").read_text())
        listeners = ENV.compile_expression(defaults["monitoring_listeners"][2:-2])
        for name, address in plan["hosts"].items():
            enabled = listeners(group_names=guests[name]["groups"],
                                monitoring_node_exporter_port=PORTS["nodes"],
                                monitoring_cadvisor_port=PORTS["cadvisor"])
            actual = {row["targets"][0] for rows in plan["targets"].values()
                      for row in rows if row["labels"]["instance"] == name}
            self.assertEqual(actual, {f"{address}:{item['port']}" for item in enabled})
        self.assertEqual(len(plan["targets"]["cadvisor"]), 1)

    def test_empty_or_ambiguous_discovery_fails(self):
        for guests in ({}, {"old": guest("docker")}, {"x": guest(ip="203.0.113.1")},
                       {"x": guest(), "y": guest()},
                       {"x": dict(guest(), addresses=["192.0.2.1", "192.0.2.2"])}):
            with self.assertRaises(ValueError):
                generate_targets(guests, LAN, PORTS)

    def test_dashboard_datasources_and_endpoints(self):
        defaults = yaml.safe_load((SERVER / "defaults/main.yaml").read_text())

        def config(name):
            return yaml.safe_load(render(SERVER / "templates" / name, **defaults))

        sources = config("datasources.yaml.j2")["datasources"]
        by_uid = {s["uid"]: s for s in sources}
        services = config("compose.yaml.j2")["services"]
        for source in sources:
            self.assertIn(source["type"], services)
            self.assertEqual(source["url"], "http://127.0.0.1:" +
                             str(defaults["monitoring_" + source["type"] + "_port"]))
        self.assertEqual(config("loki-config.yaml.j2")["server"]["http_listen_address"], "127.0.0.1")
        dashboards = list((SERVER / "files/dashboards").glob("*.json"))
        self.assertEqual(len(dashboards), 3)
        for path in dashboards:
            panels = json.loads(path.read_text())["panels"]
            queries = [q for panel in panels for q in panel.get("targets", [])]
            self.assertTrue(queries)
            for query in queries:
                self.assertEqual(by_uid[query["datasource"]["uid"]]["type"], "prometheus")
                self.assertTrue(query["expr"])

    @unittest.skipUnless(shutil.which("socat"), "socat required for loopback ACL test")
    def test_proxy_accepts_allowed_source_and_rejects_other_source(self):
        with socket.socket() as backend:
            backend.bind(("127.0.0.1", 0))
            backend.listen()
            backend.settimeout(1)
            port = backend.getsockname()[1]
            unit = render(EXPORTER / "templates/exporter.service.j2",
                          ansible_host="127.0.0.2", monitoring_allowed_network="127.0.0.1/32",
                          item={"name": "test", "port": port})
            command = unit.split("ExecStart=")[1].splitlines()[0].split()
            command[0] = shutil.which("socat")
            with subprocess.Popen(command, stderr=subprocess.DEVNULL) as proxy:
                try:
                    for _ in range(50):
                        try:
                            client = socket.create_connection(("127.0.0.2", port), 1,
                                                              ("127.0.0.1", 0))
                            break
                        except ConnectionRefusedError:
                            time.sleep(.02)
                    else:
                        self.fail("proxy failed to start")
                    with client, backend.accept()[0] as server:
                        server.sendall(b"ok")
                        self.assertEqual(client.recv(2), b"ok")
                    with socket.create_connection(("127.0.0.2", port), 1, ("127.0.0.3", 0)) as denied:
                        self.assertEqual(denied.recv(1), b"")
                    with self.assertRaises(socket.timeout):
                        backend.accept()
                finally:
                    proxy.terminate()
