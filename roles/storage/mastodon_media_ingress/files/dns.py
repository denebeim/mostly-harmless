#!/usr/bin/env python3
"""Ensure exactly one DNS-only media alias in an existing Cloudflare zone."""
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request

zone, host, target, token_path = sys.argv[1:]
assert host.endswith("." + zone)
assert all(re.fullmatch(r"[a-z0-9.-]+", value) for value in (zone, host, target))
token = Path(token_path).read_text().strip()

def cf(path, data=None):
    req = urllib.request.Request("https://api.cloudflare.com/client/v4" + path,
                                 data=json.dumps(data).encode() if data else None,
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    response = json.load(urllib.request.urlopen(req, timeout=20))
    if not response["success"]:
        raise SystemExit("Cloudflare operation failed")
    return response["result"]

zones = cf("/zones?name=" + urllib.parse.quote(zone))
assert len(zones) == 1, "Zone is ambiguous"
url = "/zones/" + zones[0]["id"] + "/dns_records"
records = cf(url + "?name=" + urllib.parse.quote(host))
if records:
    assert len(records) == 1 and records[0]["type"] == "CNAME" and records[0]["content"] == target and not records[0]["proxied"], "Conflicting media DNS record"
    print("unchanged")
else:
    cf(url, {"type": "CNAME", "name": host, "content": target, "proxied": False, "ttl": 300})
    print("changed")
