"""Guarded configuration of one datastore on an already installed PBS."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import ssl
import stat
import subprocess
import sys
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def command(*args):
    # Every caller selects a fixed executable; profile data is passed as argv.
    result = subprocess.run(args, shell=False, capture_output=True, text=True, timeout=900, check=False)
    require(result.returncode == 0, f"{Path(args[0]).name} {args[1]} failed ({result.returncode})")
    return result.stdout


def manager(*args):
    return command("/usr/sbin/proxmox-backup-manager", *args)


def manager_json(*args):
    return json.loads(manager(*args, "--output-format", "json"))


def filesystem(option, path):
    result = json.loads(command(
        "/usr/bin/findmnt", "--json", "--first-only", option, str(path),
        "--output", "TARGET,SOURCE,FSTYPE,UUID,MAJ:MIN,FSROOT,OPTIONS",
    ))
    return result["filesystems"][0]


def check_mount(expected, root, mount, uuid, fstype):
    require(expected["target"] == str(mount), "Datastore mount is absent")
    require(expected["uuid"] == uuid and expected["fstype"] == fstype,
            "Datastore filesystem identity does not match")
    require(expected["maj:min"] != root["maj:min"] and expected["fsroot"] == "/",
            "Datastore mount must be separate from the root filesystem and cover its device")
    require(expected["source"].startswith("/dev/") and "rw" in expected["options"].split(","),
            "Datastore requires a writable local block filesystem")


def backing_disks(device_number):
    result = json.loads(command(
        "/usr/bin/lsblk", "--inverse", "--list", "--json",
        "--output", "MAJ:MIN,TYPE", "--", f"/dev/block/{device_number}",
    ))
    disks = {row["maj:min"] for row in result["blockdevices"] if row["type"] == "disk"}
    require(disks, "Could not determine filesystem backing disks")
    return disks


def verify_backing(profile, mount):
    mounted = filesystem("--mountpoint", mount)
    root = filesystem("--target", "/")
    check_mount(mounted, root, mount, profile["filesystem_uuid"], profile["filesystem_type"])
    device = Path(profile["device_by_id"]).stat()
    require(stat.S_ISBLK(device.st_mode)
            and device.st_rdev == os.makedev(*map(int, mounted["maj:min"].split(":"))),
            "Mounted device does not match the declared partition")
    require(backing_disks(mounted["maj:min"]).isdisjoint(backing_disks(root["maj:min"])),
            "Datastore and root filesystem share a backing disk")
    return device.st_rdev


def validate(profile):
    required = {
        "hostname", "machine_id", "tls_sha256", "mount", "device_by_id", "filesystem_uuid",
        "filesystem_type", "minimum_free_bytes", "datastore",
    }
    require(required <= profile.keys() <= required | {"datastore_path", "backup_token", "mode"},
            "PBS profile has missing or unsupported fields")
    require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{2,31}", profile["datastore"]),
            "Invalid PBS datastore name")
    require(re.fullmatch(r"[a-f0-9]{32}", profile["machine_id"]), "Invalid machine ID")
    require(re.fullmatch(r"[a-f0-9]{64}", profile["tls_sha256"]), "Invalid certificate fingerprint")
    require(re.fullmatch(r"[a-fA-F0-9-]{36}", profile["filesystem_uuid"]),
            "Invalid filesystem UUID")
    require(profile["filesystem_type"] in {"ext4", "xfs"}, "Unsupported datastore filesystem")
    require(type(profile["minimum_free_bytes"]) is int and profile["minimum_free_bytes"] > 0,
            "Free capacity floor must be positive")
    mount = Path(profile["mount"])
    require(mount.is_absolute() and mount != Path("/") and mount.resolve() == mount,
            "Datastore mount must be a canonical absolute path without symlinks")
    device = Path(profile["device_by_id"])
    require(device.parent == Path("/dev/disk/by-id") and device.name not in {".", ".."},
            "Declare a stable /dev/disk/by-id partition path")
    if "backup_token" in profile:
        require(not profile["backup_token"].startswith("-")
                and re.fullmatch(r"[^@!\s:/\x00-\x1f\x7f]+@pbs![A-Za-z0-9_][A-Za-z0-9_.-]*", profile["backup_token"]),
                "Declare the full ID of a dedicated PBS-realm backup token")
    return mount


def inspect(profile, mount):
    require(command("/usr/bin/hostname", "--fqdn").strip() == profile["hostname"],
            "PBS hostname does not match")
    require(Path("/etc/machine-id").read_text().strip() == profile["machine_id"],
            "PBS machine ID does not match")
    certificate = Path("/etc/proxmox-backup/proxy.pem").read_text()
    der = ssl.PEM_cert_to_DER_cert(certificate.split("-----END CERTIFICATE-----", 1)[0]
                                 + "-----END CERTIFICATE-----")
    require(hashlib.sha256(der).hexdigest() == profile["tls_sha256"],
            "PBS TLS certificate fingerprint does not match")
    require(command("/usr/bin/systemctl", "is-active", "proxmox-backup-proxy").strip() == "active",
            "PBS API proxy is not ready")
    verify_backing(profile, mount)
    stats = os.statvfs(mount)
    require(stats.f_bavail * stats.f_frsize >= profile["minimum_free_bytes"],
            "Datastore filesystem is below its free space floor")

    name = profile["datastore"]
    path = Path(profile.get("datastore_path", str(mount / name)))
    require((path == mount or path.parent == mount) and path.resolve() == path,
            "Datastore must be the pinned mount or a direct child without symlinks")
    require(not path.is_symlink() and (not path.exists() or path.is_dir()),
            "Datastore path must be a directory on the pinned mount")
    if path.exists():
        require(filesystem("--target", path)["target"] == str(mount),
                "Datastore path is on a different mount")
    stores = manager_json("datastore", "list")
    existing = next((store for store in stores if store["name"] == name), None)
    for store in stores:
        other = Path(store["path"]).resolve()
        if store["name"] != name:
            require(other != path and other not in path.parents and path not in other.parents,
                    "Datastore overlaps another configured path")
    if existing is None:
        require(not path.exists() or not any(path.iterdir()),
                "Refusing to initialize a populated datastore path")
    else:
        require(existing["path"] == str(path), "Datastore name is already bound to another path")
        for permission in ("-w", "-x"):
            command("/usr/sbin/runuser", "-u", "backup", "--", "/usr/bin/test", permission, str(path))
    return path, existing


def active_identity(rows, key, identifier):
    row = next((item for item in rows if item[key] == identifier), None)
    return row is not None and row.get("enable", True) and (
        not row.get("expire") or row["expire"] > time.time()
    )


def backup_permissions(auth_id, acl_path):
    permissions = manager_json("user", "permissions", auth_id)
    for path, privileges in permissions.items():
        require(not privileges or (
            (path == acl_path or path.startswith(acl_path + "/"))
            and set(privileges) <= {"Datastore.Backup"}
        ), "Backup identity already has privileges outside the declared scope")
    return permissions.get(acl_path, {}).get("Datastore.Backup") is True


def missing_backup_grants(token, name):
    user = token.split("!", 1)[0]
    require(active_identity(manager_json("user", "list"), "userid", user),
            "Dedicated PBS backup user is missing, disabled or expired")
    tokens = manager_json("user", "list-tokens", user)
    require(active_identity(tokens, "tokenid", token),
            "Dedicated PBS backup token is missing, disabled or expired")
    require(all(row["tokenid"] == token for row in tokens),
            "Backup user must be dedicated to the declared token")
    acl_path = f"/datastore/{name}"
    rows = manager_json("acl", "list")
    missing = []
    for identity in (user, token):
        effective = backup_permissions(identity, acl_path)
        # PBS versions can represent a token as a user-type ACL entry.
        kinds = {"user", "token"} if identity == token else {"user"}
        direct = [row for row in rows if row["ugid_type"] in kinds and row["ugid"] == identity]
        require(all(row["path"] == acl_path and row["roleid"] == "DatastoreBackup"
                    and row["propagate"] is True for row in direct),
                "Backup identity has a conflicting direct ACL")
        if not direct:
            missing.append(identity)
        elif not effective and not (identity == token and user in missing):
            raise ValueError("Backup ACL is present but the effective grant is missing")
    return acl_path, missing


def create_datastore(profile, mount, path):
    # Hold the mounted directory open during the job so a normal unmount fails.
    fd = os.open(mount, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        device = verify_backing(profile, mount)
        require(os.fstat(fd).st_dev == device, "Opened directory is not on the pinned filesystem")
        require(path.resolve() == path and (not path.exists() or (
            path.is_dir() and filesystem("--target", path)["target"] == str(mount)
            and path.stat().st_dev == device and not any(path.iterdir())
        )), "Datastore path changed before creation")
        manager("datastore", "create", profile["datastore"], str(path), "--verify-new", "true")
        require(verify_backing(profile, mount) == device, "Datastore mount changed during creation")
        require(path.stat().st_dev == device and filesystem("--target", path)["target"] == str(mount),
                "Created datastore is not on the pinned filesystem")
    finally:
        os.close(fd)


def reconcile(profile, apply):
    require(not apply or profile.get("mode") == "lab",
            "PBS writes require an explicit lab profile")
    mount = validate(profile)
    path, existing = inspect(profile, mount)
    name = profile["datastore"]
    token = profile.get("backup_token")
    acl_path, grants = missing_backup_grants(token, name) if token else (None, [])
    if existing is None:
        print("Plan: create the datastore with verification of new backups enabled")
        if apply:
            create_datastore(profile, mount, path)
            print("PBS_CHANGE datastore created")
    elif not existing.get("verify-new", False):
        print("Plan: enable verification of new backups")
        if apply:
            manager("datastore", "update", name, "--verify-new", "true")
            print("PBS_CHANGE verification enabled")
    else:
        print("Datastore and new-backup verification already match")
    if grants:
        print("Plan: grant DatastoreBackup only on the pinned datastore")
        if apply:
            for identity in grants:
                manager("acl", "update", acl_path, "DatastoreBackup", "--auth-id", identity,
                        "--propagate", "true")
                print("PBS_CHANGE scoped backup grant added")
            require(not missing_backup_grants(token, name)[1],
                    "Backup grants did not converge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=json.loads)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        if args.apply:
            with open("/run/lock/mostly-harmless-pbs-service.lock", "a", encoding="utf-8") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                reconcile(args.profile, True)
        else:
            reconcile(args.profile, False)
    except (OSError, ValueError, KeyError, IndexError, TypeError, subprocess.TimeoutExpired) as error:
        print(f"PBS reconciliation refused or failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
