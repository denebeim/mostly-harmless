"""Validate the pinned managed host inventory without displaying site data."""

import ipaddress
import json
import re
from pathlib import Path

from check_private_checkout import CheckoutError, check, git


def validate(data):
    header = "name,ip,mac,in_etc_hosts,zone_group"
    lines = data.splitlines()
    if len(lines) < 2 or lines[0] != header:
        raise ValueError
    names, addresses, macs = set(), set(), set()
    for line in lines[1:]:
        name, address, mac, include, group = line.split(",")
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", name):
            raise ValueError
        if name.lower() in names or ipaddress.IPv4Address(address) in addresses:
            raise ValueError
        names.add(name.lower())
        addresses.add(ipaddress.IPv4Address(address))
        if mac:
            if not re.fullmatch(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", mac):
                raise ValueError
            if mac.lower() in macs:
                raise ValueError
            macs.add(mac.lower())
        if include not in ("true", "false") or not re.fullmatch(r"[\w-]+", group):
            raise ValueError


def validate_domains(data):
    domains = json.loads(data)
    if not isinstance(domains, dict) or set(domains) != {"site_local_label", "site_parent_domain"}:
        raise ValueError
    local = domains["site_local_label"]
    parent = domains["site_parent_domain"]
    if not isinstance(local, str) or not isinstance(parent, str):
        raise ValueError
    if "." in local or "." not in parent or len(local + "." + parent) > 253:
        raise ValueError
    for label in [local, *parent.split(".")]:
        if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label):
            raise ValueError


def validate_subnets(data, inventory):
    model = json.loads(data)
    if not isinstance(model, dict) or set(model) != {"site_networks"}:
        raise ValueError
    networks = model["site_networks"]
    if not isinstance(networks, dict) or set(networks) != {"lan", "iot"}:
        raise ValueError
    hosts = dict(row.split(",")[:2] for row in inventory.splitlines()[1:])
    seen = set()
    for name, groups in (("lan", {"user", "vm"}), ("iot", {"iot"})):
        entry = networks[name]
        router = "router_host" if name == "lan" else "router_offset"
        if not isinstance(entry, dict) or set(entry) != {"subnet", "pools", router}:
            raise ValueError
        network = ipaddress.IPv4Network(entry["subnet"])
        if network.prefixlen != 24 or network in seen:
            raise ValueError
        seen.add(network)
        if name == "lan":
            for label in ("services", entry[router]):
                if label not in hosts or ipaddress.IPv4Address(hosts[label]) not in network.hosts():
                    raise ValueError
        elif type(entry[router]) is not int or not 1 <= entry[router] <= 254:
            raise ValueError
        pools = entry["pools"]
        if not isinstance(pools, dict) or set(pools) != groups:
            raise ValueError
        allocated = set()
        for bounds in pools.values():
            if not isinstance(bounds, list) or len(bounds) != 2:
                raise ValueError
            start, end = bounds
            if type(start) is not int or type(end) is not int or not 1 <= start <= end <= 254:
                raise ValueError
            addresses = range(start, end + 1)
            if allocated.intersection(addresses):
                raise ValueError
            allocated.update(addresses)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    try:
        check(root)
        inputs = {}
        for filename in ("hosts.csv", "domains.json", "subnets.json"):
            source = root / "pii/network" / filename
            if source.resolve() != source:
                raise ValueError
            data = source.read_text()
            if data.rstrip("\n") != git(root / "pii", "show", f"HEAD:network/{filename}"):
                raise ValueError
            inputs[filename] = data
        validate(inputs["hosts.csv"])
        validate_domains(inputs["domains.json"])
        validate_subnets(inputs["subnets.json"], inputs["hosts.csv"])
    except (CheckoutError, OSError, TypeError, ValueError):
        raise SystemExit("Invalid private checkout or managed host inventory") from None
    if (root / "pii/migration/hosts.md").exists():
        raise SystemExit("Managed host review pending under #127. Deployment blocked.")
