#!/usr/bin/env python3
"""Build one deployment and file-SD plan from the current Ansible inventory."""

import json
import sys
from ipaddress import IPv4Address, IPv4Network


def generate_targets(guests, subnet, ports):
    lan = IPv4Network(subnet)
    if len(set(ports.values())) != 2 or not all(1024 <= p <= 65535 for p in ports.values()):
        raise ValueError("Expected two distinct unprivileged exporter ports")
    hosts = {}
    targets = {"nodes": [], "cadvisor": []}
    for name, guest in sorted(guests.items()):
        groups = guest["groups"]
        if not {"running", "tag_monitoring"}.issubset(groups):
            continue
        if guest["status"] != "running" or guest["os"] != "ubuntu":
            continue
        choices = {ip for ip in guest["addresses"] if IPv4Address(ip) in lan}
        if len(choices) != 1 or choices.intersection(hosts.values()):
            raise ValueError(f"{name} needs one unique LAN address")
        address = hosts[name] = choices.pop()
        for job in targets:
            if job == "cadvisor" and "tag_docker" not in groups:
                continue
            targets[job].append({
                "targets": [f"{address}:{ports[job]}"],
                "labels": {"instance": name, "ip": address},
            })
    if not hosts:
        raise ValueError("No running Ubuntu guests in tag_monitoring")
    return {"hosts": hosts, "targets": targets}


if __name__ == "__main__":
    json.dump(generate_targets(**json.load(sys.stdin)), sys.stdout)
