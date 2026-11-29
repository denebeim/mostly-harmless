#!/usr/bin/env python3
"""Reconcile service-owned A, AAAA and CNAME records in private BIND zones."""
import argparse
import ipaddress
import json
import os
import re
import subprocess
import sys

TYPES = ("A", "AAAA", "CNAME")
HOSTNAME = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9-]+\Z")
OWNER = re.compile(r"[a-z0-9][a-z0-9-]{0,62}\Z")


def lookup(port, name, kind):
    output = subprocess.check_output(
        ["dig", "@127.0.0.1", "-p", str(port), name, kind, "+norecurse",
         "+noall", "+comments", "+answer", "+tries=1", "+time=3"],
        text=True,
    )
    if not re.search(r"status: (?:NOERROR|NXDOMAIN),", output) or not re.search(
        r"flags: [^;]*\baa\b", output
    ):
        raise ValueError(f"BIND did not answer authoritatively for {name}")
    return [
        (int(ttl), value) for line in output.splitlines()
        if line and not line.startswith(";")
        for owner, ttl, _, rdtype, value in [line.split(maxsplit=4)]
        if owner == name and rdtype == kind
    ]


def plan(record, port, zones):
    raw_name = record["name"]
    kind = record["type"]
    owner = record["owner"]
    if not HOSTNAME.fullmatch(raw_name) or kind not in TYPES or not OWNER.fullmatch(owner):
        raise ValueError(f"Invalid private record: {raw_name}")
    zone = next((zone for zone in zones if raw_name.endswith("." + zone)), None)
    if not zone:
        raise ValueError(f"No private zone for {raw_name}")
    name = raw_name + "."
    marker = f"_mostly-harmless-{kind.lower()}.{name}"
    owned = f'"{owner}"'
    state = record.get("state", "present")
    if state not in ("present", "absent"):
        raise ValueError(f"Invalid state for {name}")
    target = None
    ttl = record.get("ttl", 300)
    if type(ttl) is not int or not 1 <= ttl <= 86400:
        raise ValueError(f"Invalid TTL for {name}")
    if state == "present":
        content = record["content"].lower().rstrip(".")
        if kind == "CNAME":
            if not HOSTNAME.fullmatch(content) or content == raw_name:
                raise ValueError(f"Invalid private alias target for {name}")
            target = content + "."
        else:
            address = ipaddress.ip_address(content)
            if address.version != {"A": 4, "AAAA": 6}[kind]:
                raise ValueError(f"Address family mismatch for {name}")
            target = str(address)
    current = lookup(port, name, kind)
    ownership = lookup(port, marker, "TXT")
    if ownership and [value for _, value in ownership] != [owned]:
        raise ValueError(f"Ownership mismatch for {name} {kind}")
    if len(current) > 1 or (current and not ownership):
        raise ValueError(f"Existing record requires explicit migration: {name} {kind}")
    if (target is not None or ownership) and lookup(port, name, "DHCID"):
        raise ValueError(f"Kea owns {name}")
    if target is not None:
        exclusive = ("A", "AAAA") if kind == "CNAME" else ("CNAME",)
        for other_kind in exclusive:
            if lookup(port, name, other_kind):
                raise ValueError(f"Conflicting {other_kind} record at {name}")
    if (target is None and not ownership) or (ownership and current == [(ttl, target)]):
        return None
    marker_match = f"yxrrset {marker} TXT {owned}" if ownership else f"nxrrset {marker} TXT"
    previous = f"yxrrset {name} {kind} {current[0][1]}" if current else f"nxrrset {name} {kind}"
    transaction = [
        f"zone {zone}.", f"prereq {marker_match}", f"prereq {previous}",
        f"update delete {name} {kind}", f"update delete {marker} TXT",
    ]
    if target is not None:
        transaction += [
            f"update add {name} {ttl} {kind} {target}",
            f"update add {marker} 300 TXT {owned}",
        ]
    return transaction + ["send"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--zone", action="append", required=True)
    args = parser.parse_args()
    try:
        records = json.load(sys.stdin)
        seen = set()
        plans = []
        for record in records:
            key = record["name"], record["type"]
            if key in seen:
                raise ValueError(f"Duplicate private declaration: {key}")
            seen.add(key)
            transaction = plan(record, args.port, args.zone)
            if transaction:
                plans.append((record, transaction))
        if any((name, "CNAME") in seen for name, kind in seen if kind != "CNAME"):
            raise ValueError("A CNAME and an address cannot share the same private name")
        for record, transaction in plans:
            print(f"{record.get('state', 'present')} {record['type']} {record['name']}", flush=True)
            if args.apply:
                key = os.environ["SERVICE_DNS_BIND_KEY"]
                secret = os.environ["SERVICE_DNS_BIND_SECRET"]
                payload = ["server 127.0.0.1 " + str(args.port),
                           f"key hmac-sha256:{key} {secret}", *transaction, ""]
                result = subprocess.run(
                    ["nsupdate"], input="\n".join(payload), text=True, capture_output=True,
                )
                if result.returncode:
                    raise ValueError(f"BIND update rejected for {record['name']}")
                if plan(record, args.port, args.zone):
                    raise ValueError(f"BIND verification failed for {record['name']}")
    except (KeyError, ValueError, subprocess.SubprocessError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
