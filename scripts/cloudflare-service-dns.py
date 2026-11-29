#!/usr/bin/env python3
"""Reconcile explicitly owned, single-value Cloudflare service records."""
import argparse
import ipaddress
import json
import os
import re
import sys

import requests

ZONE = "deepthot.org"
PRIVATE = ("local.deepthot.org", "iot.deepthot.org")
HOSTNAME = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9-]+\Z")


def within(name, zone):
    return name == zone or name.endswith("." + zone)


def desired_record(owner, record):
    name = record["name"]
    kind = record["type"]
    if (not HOSTNAME.fullmatch(name) or not within(name, ZONE)
            or any(within(name, zone) for zone in PRIVATE)):
        raise ValueError(f"Invalid public service name: {name}")
    if kind not in ("A", "AAAA", "CNAME"):
        raise ValueError(f"Unsupported service record type: {kind}")
    if record.get("state", "present") not in ("present", "absent"):
        raise ValueError(f"Invalid state for {name}")
    desired = {"name": name, "type": kind, "comment": f"Mostly Harmless service: {owner}"}
    if record.get("state") == "absent":
        return desired
    target = record["content"].lower().rstrip(".")
    if kind == "CNAME":
        if not HOSTNAME.fullmatch(target) or any(within(target, zone) for zone in PRIVATE):
            raise ValueError(f"Invalid public alias target for {name}")
    else:
        address = ipaddress.ip_address(target)
        if address.version != {"A": 4, "AAAA": 6}[kind] or not address.is_global:
            raise ValueError(f"Invalid public address for {name}")
        target = str(address)
    ttl, proxied = record["ttl"], record["proxied"]
    if type(ttl) is not int or (ttl != 1 and not 60 <= ttl <= 86400):
        raise ValueError(f"Invalid Cloudflare TTL for {name}")
    if type(proxied) is not bool or (proxied and ttl != 1):
        raise ValueError(f"Explicit proxy status and automatic TTL required for proxied {name}")
    return dict(desired, content=target, ttl=ttl, proxied=proxied)


def api(session, method, suffix="", **kwargs):
    response = session.request(method, suffix, timeout=20, **kwargs)
    if not response.ok:
        raise ValueError(f"Cloudflare {method} returned HTTP {response.status_code}")
    reply = response.json()
    if not reply.get("success"):
        raise ValueError(f"Cloudflare rejected {method}")
    return reply


def plan_record(record, desired, existing):
    name, kind = desired["name"], desired["type"]
    matches = [item for item in existing if item["type"] == kind]
    if len(matches) > 1:
        raise ValueError(f"Multiple {kind} records at {name}")
    current = next(iter(matches), None)
    if record.get("state") == "absent":
        if current is None:
            return None
        if current.get("comment") != desired["comment"]:
            raise ValueError(f"Ownership mismatch for {name} {kind}")
        return "DELETE", current, None
    if any(item["type"] != kind and "CNAME" in (item["type"], kind) for item in existing):
        raise ValueError(f"Conflicting record at {name}")
    if current is None:
        return "POST", None, desired
    equal = all(current.get(key) == value for key, value in desired.items() if key != "comment")
    if current.get("comment") != desired["comment"]:
        if record.get("adopt_id") == current["id"] and equal and not current.get("comment"):
            return "PATCH", current, {"comment": desired["comment"]}
        raise ValueError(f"Ownership mismatch for {name} {kind}")
    if equal:
        return None
    return "PATCH", current, desired


def reconcile(records, apply):
    if not records:
        return []
    token = os.environ["SERVICE_DNS_CLOUDFLARE_TOKEN"]
    zone_id = os.environ["SERVICE_DNS_CLOUDFLARE_ZONE_ID"]
    if not token:
        raise ValueError("Missing Cloudflare DNS token")
    if not re.fullmatch(r"[a-f0-9]{32}", zone_id):
        raise ValueError("Invalid Cloudflare zone ID")
    url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records"
    seen = set()
    plan = []
    with requests.Session() as session:
        session.headers["Authorization"] = f"Bearer {token}"
        for entry in records:
            desired = desired_record(entry["owner"], entry)
            key = desired["name"], desired["type"]
            if key in seen:
                raise ValueError(f"Duplicate service declaration: {key}")
            seen.add(key)
            existing = []
            page = 1
            while True:
                reply = api(session, "GET", url, params={
                    "name.exact": desired["name"], "page": page, "per_page": 100,
                })
                existing.extend(reply["result"])
                if page >= reply["result_info"]["total_pages"]:
                    break
                page += 1
            change = plan_record(entry, desired, existing)
            if change:
                plan.append((key, change))
        public_aliases = {name for name, kind in seen if kind == "CNAME"}
        if any(name in public_aliases and kind != "CNAME" for name, kind in seen):
            raise ValueError("A CNAME and an address cannot share the same public name")
        for (name, kind), (method, current, desired) in plan:
            print(f"{method} {kind} {name}", flush=True)
            if apply:
                target = f"{url}/{current['id']}" if current else url
                options = {"json": desired} if desired else {}
                result = api(session, method, target, **options)["result"]
                if method == "DELETE" and result.get("id") != current["id"]:
                    raise ValueError(f"Cloudflare did not confirm removal of {name}")
                if method != "DELETE" and any(result.get(key) != value for key, value in desired.items()):
                    raise ValueError(f"Cloudflare response differs from the requested change for {name}")
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        reconcile(json.load(sys.stdin), args.apply)
    except (ValueError, KeyError, requests.RequestException) as error:
        if isinstance(error, requests.RequestException):
            print("Cloudflare HTTPS request failed", file=sys.stderr)
        else:
            print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
