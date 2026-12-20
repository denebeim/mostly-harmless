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


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    try:
        check(root)
        for filename, validator in (("hosts.csv", validate), ("domains.json", validate_domains)):
            source = root / "pii/network" / filename
            if source.resolve() != source:
                raise ValueError
            data = source.read_text()
            if data.rstrip("\n") != git(root / "pii", "show", f"HEAD:network/{filename}"):
                raise ValueError
            validator(data)
    except (CheckoutError, OSError, ValueError):
        raise SystemExit("Invalid private checkout or managed host inventory") from None
    if (root / "pii/migration/hosts.md").exists():
        raise SystemExit("Managed host review pending under #127. Deployment blocked.")
