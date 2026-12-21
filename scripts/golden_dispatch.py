#!/usr/bin/env python3
"""Forced-command SSH endpoint for the dedicated image-builder key."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, "/usr/local/lib/deepthot-images")
from golden_proxmox import main as operate

BASE = Path("/mnt/pve/heartogold/deepthot-images")


def identity(key, proposed=None):
    match = re.fullmatch(r"(ubuntu)-\d{2}-04|(rocky)-\d{1,2}|(debian)-\d{1,2}", key)
    if not match:
        raise ValueError("Unsupported distribution/release identity")
    registry = Path("/etc/deepthot-images/identities.json")
    entries = json.loads(registry.read_text()) if registry.exists() else {}
    catalog = json.loads(Path("/etc/deepthot-images/catalog.json").read_text())
    for entry in catalog["images"]:
        if entry["key"] in entries and entries[entry["key"]] != entry["template_id"]:
            raise ValueError("Existing release identity cannot be reassigned")
        entries[entry["key"]] = entry["template_id"]
    if key not in entries:
        base = {"ubuntu":1000,"rocky":1100,"debian":1200}[key.split("-")[0]]
        if proposed is None or not base <= proposed < base+100 or proposed in entries.values():
            raise ValueError("New release requires an unused ID in its distribution range")
        entries[key] = proposed
    temporary = registry.with_suffix(".next")
    temporary.write_text(json.dumps(entries,indent=2)+"\n")
    os.replace(temporary,registry)
    return entries[key]


def dispatch(data, stream):
    key = data["key"]
    action = data["action"]
    proposed = int(data["vmid"])-200000 if action == "template" else (int(data["template_id"]) if action == "upload" else None)
    template_id = identity(key, proposed)
    if action == "upload":
        count = int(data["bytes"])
        if not 0 < count <= 2 * 1024**3:
            raise ValueError("Unexpected artifact size")
        directory = BASE / key
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / "prepared.qcow2"
        temporary = directory / "upload.part"
        h = hashlib.sha256()
        with temporary.open("wb") as out:
            while count:
                chunk = stream.read(min(count, 8*1024*1024))
                if not chunk:
                    raise EOFError("Incomplete artifact upload")
                out.write(chunk)
                h.update(chunk)
                count -= len(chunk)
            out.flush()
            os.fsync(out.fileno())
        if h.hexdigest() != data["sha256"]:
            temporary.unlink()
            raise ValueError("Upload checksum mismatch")
        os.replace(temporary, target)
        return {"status":"uploaded","path":str(target)}
    vmid = int(data["vmid"])
    candidates = {template_id + 200000}
    tests = {template_id + 80000, template_id + 180000}
    allowed = {
        "template":candidates, "mark-accepted":candidates, "check-candidate":candidates,
        "delete-candidate":candidates, "promote":{template_id},
        "clone":tests, "ready":tests, "exec":tests, "console-keys":tests,
        "grow":tests, "delete":tests,
    }
    if action not in allowed or vmid not in allowed[action]:
        raise ValueError("Operation outside owned image namespace")
    if action == "clone" and data["template_id"] not in candidates:
        raise ValueError("Clone source must be the candidate")
    if action == "promote" and data["candidate_id"] not in candidates:
        raise ValueError("Unexpected promotion source")
    if action in ["template","promote"]:
        data["path"] = str(BASE / key / "prepared.qcow2")
        data["storage"] = "heartogold"
    if action == "template":
        data.update(bridge="vmbr0",dns="192.168.42.2",search_domain="local.deepthot.org")
    if action == "clone":
        data["storage"] = "heartogold"
        if not 1 <= int(data["disk_gib"]) <= 32:
            raise ValueError("Test disk size outside budget")
        if not 256 <= int(data["memory_mib"]) <= 2048:
            raise ValueError("Test memory outside budget")
    return operate(data)


if __name__ == "__main__":
    line = sys.stdin.buffer.readline(65536)
    if not line.endswith(b"\n"):
        raise ValueError("Missing request header")
    request = json.loads(line)
    with open("/run/lock/deepthot-images.lock","a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        print(json.dumps(dispatch(request,sys.stdin.buffer)))
