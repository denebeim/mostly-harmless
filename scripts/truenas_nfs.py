#!/usr/bin/env python3
"""Capture TrueNAS NFS policy or reproduce it on a pinned lab appliance."""

import ipaddress
import json
import subprocess
import sys
from pathlib import PurePosixPath

from truenas_storage import Appliance, Middleware, appliance_lock, require


NFS_FIELDS = (
    "servers", "allow_nonroot", "protocols", "v4_v3owner", "v4_krb",
    "v4_domain", "mountd_port", "rpcstatd_port", "rpclockd_port",
    "mountd_log", "statd_lockd_log", "bindip",
)
SHARE_FIELDS = (
    "path", "aliases", "comment", "enabled", "hosts", "networks", "ro",
    "security", "maproot_user", "maproot_group", "mapall_user", "mapall_group",
)


def select(row, fields):
    return {field: row[field] for field in fields}


def capture(source):
    appliance = Middleware(source)
    node = appliance.remote("hostname", "-s").strip()
    require(node == source["proxmox_node"], "Wrong Proxmox node")
    uuid = appliance.guest("/usr/bin/cat", "/sys/class/dmi/id/product_uuid")
    require(uuid.lower() == source["vm_uuid"].lower(), "Wrong guest UUID")
    version = appliance.call("system.version")
    require(version == source["version"], "Wrong TrueNAS version")
    def snapshot():
        nfs = appliance.find("service", {"service": "nfs"})
        require(nfs is not None and nfs["state"] in {"RUNNING", "STOPPED"},
                "Unexpected NFS service state during capture")
        shares = appliance.call("sharing.nfs.query")
        return {
            "version": version,
            "nfs": normalized(appliance.call("nfs.config"), NFS_FIELDS),
            "start_on_boot": nfs["enable"],
            "running": nfs["state"] == "RUNNING",
            "shares": sorted((normalized(row, SHARE_FIELDS) for row in shares),
                             key=lambda row: row["path"]),
        }

    with appliance_lock(appliance):
        policy = snapshot()
        require(policy == snapshot(), "NFS policy changed during capture; retry after changes settle")
        return policy


def normalized(row, fields):
    result = select(row, fields)
    for field, value in result.items():
        if isinstance(value, list):
            result[field] = sorted(value)
    return result


def plan(appliance, policy):
    profile = appliance.profile
    network = ipaddress.ip_network(profile["lab_network"])
    nfs = policy["nfs"]
    require(set(nfs) == set(NFS_FIELDS), "Unexpected NFS service fields")
    require(set(nfs["bindip"]) <= {profile["address"]}, "Unexpected NFS bind address")
    require(type(policy["start_on_boot"]) is bool and type(policy["running"]) is bool,
            "NFS service flags must be booleans")
    root = PurePosixPath("/mnt", profile["pool"])
    allow_mappings = policy.get("allow_explicit_id_mappings", False)
    require(type(allow_mappings) is bool, "allow_explicit_id_mappings must be boolean")
    desired = {}
    for share in policy["shares"]:
        require(set(share) == set(SHARE_FIELDS), "Unexpected NFS export fields")
        path = PurePosixPath(share["path"])
        require(path.is_relative_to(root) and path != root and ".." not in path.parts
                and str(path) == share["path"], "Export must use a dataset under the lab pool")
        mappings = ("maproot_user", "maproot_group", "mapall_user", "mapall_group")
        require(allow_mappings or not any(share[key] for key in mappings),
                "Explicit NFS identity mappings require an approved lab policy")
        require(not share["aliases"], "NFS aliases require separate review")
        require(share["hosts"] or share["networks"], "An export needs explicit lab clients")
        require(all(ipaddress.ip_address(host) in network for host in share["hosts"])
                and all(ipaddress.ip_network(cidr).subnet_of(network) for cidr in share["networks"]),
                "Export clients must belong to the isolated lab")
        require(share["path"] not in desired, "Duplicate NFS export path")
        desired[share["path"]] = share

    datasets = {row.get("mountpoint"): row for row in appliance.call("pool.dataset.query")}
    existing = {}
    for row in appliance.call("sharing.nfs.query"):
        path = row["path"]
        require(path in desired and path not in existing, "Unexpected or duplicate NFS export")
        existing[path] = row

    changes = []
    current_nfs = normalized(appliance.call("nfs.config"), NFS_FIELDS)
    desired_nfs = normalized(nfs, NFS_FIELDS)
    updates = {key: nfs[key] for key in NFS_FIELDS if current_nfs[key] != desired_nfs[key]}
    if updates:
        changes.append(("nfs.update", [updates]))
    for path, share in desired.items():
        dataset = datasets.get(path)
        require(dataset is not None and dataset["type"] == "FILESYSTEM" and not dataset["locked"],
                "Expected an unlocked, separately prepared lab dataset for each export")
        row = existing.get(path)
        if row is None:
            changes.append(("sharing.nfs.create", [share]))
        elif normalized(row, SHARE_FIELDS) != normalized(share, SHARE_FIELDS):
            changes.append(("sharing.nfs.update", [row["id"], share]))

    service = appliance.find("service", {"service": "nfs"})
    require(service is not None and service["state"] in {"RUNNING", "STOPPED"},
            "Unexpected NFS service state")
    if service["enable"] != policy["start_on_boot"]:
        changes.append(("service.update", [service["id"], {"enable": policy["start_on_boot"]}]))
    if (service["state"] == "RUNNING") != policy["running"]:
        verb = "start" if policy["running"] else "stop"
        changes.append((f"service.{verb}", ["nfs"]))
    return changes


def reconcile(profile, policy, apply):
    appliance = Appliance(profile)
    with appliance_lock(appliance):
        return reconcile_locked(appliance, policy, apply)


def reconcile_locked(appliance, policy, apply):
    profile = appliance.profile
    disks = appliance.verify()
    pool = appliance.find("pool", {"name": profile["pool"]}, sole=True)
    require(pool is not None and pool["status"] == "ONLINE", "Expected one healthy lab pool")
    data = pool["topology"]["data"]
    require(len(data) == 1 and data[0]["type"] == "MIRROR"
            and {row.get("disk") for row in data[0]["children"]} == set(disks)
            and not any(rows for kind, rows in pool["topology"].items() if kind != "data"),
            "Pool must use the verified lab data disks")
    require(policy["version"] == profile["version"], "NFS policy version must match the target")
    changes = plan(appliance, policy)
    if apply:
        for method, args in changes:
            result = appliance.call(method, *args)
            require(result is not False, f"TrueNAS returned failure for {method}")
        require(not plan(appliance, policy), "NFS settings did not converge")
    return {"applied": apply, "changes": [method for method, _ in changes]}


def main():
    request = json.load(sys.stdin)
    if request["operation"] == "capture":
        result = capture(request["profile"])
    else:
        require(request["operation"] == "reconcile" and type(request["apply"]) is bool,
                "Invalid NFS operation")
        result = reconcile(request["profile"], request["policy"], request["apply"])
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"TrueNAS NFS policy refused or failed: {exc}")
