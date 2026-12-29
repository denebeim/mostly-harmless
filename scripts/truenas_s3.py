#!/usr/bin/env python3
"""Create a native application-specific bucket without modifying existing buckets."""
import json
import os
from pathlib import Path
import stat
import sys

from truenas_storage import Middleware, require


def provision(profile, apply):
    nas = Middleware(profile)
    changes = []
    require(nas.call("system.info")["hostname"] == profile["hostname"], "Wrong appliance")
    require(nas.call("system.info")["version"].startswith("27."), "Native S3 requires TrueNAS 27")
    bucket = profile["bucket"]
    require(bucket.get("layout") == "BUCKET" and bucket.get("grants") == [] and
            bucket.get("permissions_model", "S3") == "S3",
            "Require a new app-specific bucket with no additional principals")
    owner = bucket["owner"]
    name = bucket["name"]
    listener = profile["listener"]
    require(listener["address"] in nas.call("s3.bindip_choices") and
            listener["address"] not in ("0.0.0.0", "::"), "Require explicit S3 bind address")
    require(not listener.get("tls") or profile.get("certificate") is not None,
            "TLS requires a certificate matching the endpoint")
    keys = nas.call("s3.accesskey.query")
    buckets = nas.call("sharing.s3.query")
    existing_bucket = next((b for b in buckets if b["name"] == name), None)
    if existing_bucket:
        require(all(existing_bucket.get(k) == v for k, v in bucket.items() if k != "grants"),
                "Existing bucket differs from requested configuration; refusing to modify")
        allowed_grants = [[]]
        if profile.get("reader"):
            reader = nas.find("user", {"username": profile["reader"]})
            if reader:
                allowed_grants.append([{"principal_type": "USER", "xid": reader["uid"], "access": "READONLY"}])
        actual_grants = [{k: g[k] for k in ("principal_type", "xid", "access")}
                         for g in existing_bucket["grants"]]
        require(actual_grants in allowed_grants, "Existing bucket grants differ")
    key_name = name
    existing_key = next((k for k in keys if k["name"] == key_name), None)
    credentials = Path(profile["credentials_file"]).expanduser()
    require(credentials.is_absolute(), "Use an absolute private credentials path")
    if credentials.exists():
        require(not credentials.is_symlink() and credentials.is_file() and
                stat.S_IMODE(credentials.stat().st_mode) == 0o600,
                "Credentials file must be a regular private 0600 file")
        require(existing_key is not None, "Credentials exist but matching access key is missing")
        saved = json.loads(credentials.read_text())
        require(saved["access_key"] == existing_key["access_key"],
                "Saved credentials do not match the existing key")
    else:
        require(existing_key is None, "Existing access key has no local credentials; will not rotate")
    if existing_key:
        require(existing_key["username"] == owner and not existing_key["manage_buckets"],
                "Existing access key ownership/scope differs")
    config = nas.call("s3.config")
    desired = {"listeners": [listener], "certificate": profile.get("certificate"),
               "region": profile.get("region", "us-east-1")}
    if any(config.get(k) != v for k, v in desired.items()):
        require(not buckets and not keys and not config["listeners"] and not config["global_grants"],
                "Refusing to change shared or existing S3 configuration")
        changes.append("configure S3 listener")
        if apply:
            nas.call("s3.update", desired)
    user = nas.find("user", {"username": owner})
    if user:
        require(user["password_disabled"] and not user["smb"] and not user.get("roles") and
                not user.get("sshpubkey") and not user.get("sudo_commands") and
                not user.get("sudo_commands_nopasswd"), "Existing S3 owner is not a scoped service account")
    else:
        changes.append("create S3 owner")
        if apply:
            nas.call("user.create", {"username": owner, "full_name": name + " S3 service",
                                     "group_create": True, "password_disabled": True, "smb": False,
                                     "shell": "/usr/sbin/nologin"})
    if not existing_bucket:
        require(not nas.call("pool.dataset.query", [["id", "=", bucket["dataset"]]]),
                "Requested dataset already exists without the S3 bucket")
        changes.append("create bucket")
        if apply:
            nas.call("sharing.s3.create", bucket)
    if not existing_key:
        changes.append("create access key and save credentials")
        if apply:
            credentials.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            require(stat.S_IMODE(credentials.parent.stat().st_mode) == 0o700,
                    "Credentials directory must be 0700")
            key = nas.call("s3.accesskey.create", {"name": key_name, "username": owner,
                                                  "manage_buckets": False})
            # Persist the one-time secret before emitting any result.
            fd = os.open(credentials, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as file:
                json.dump({"access_key": key["access_key"], "secret": key["secret"]}, file)
                file.flush()
                os.fsync(file.fileno())
    service = nas.find("service", {"service": "s3"})
    require(service, "S3 service missing")
    if not service["enable"]:
        changes.append("enable S3 service")
        if apply:
            nas.call("service.update", service["id"], {"enable": True})
    if service["state"] != "RUNNING":
        changes.append("start S3 service")
        if apply:
            nas.guest("midclt", "call", "-j", "service.control", "START", "s3")
            require(nas.find("service", {"service": "s3"})["state"] == "RUNNING",
                    "S3 service did not become RUNNING")
    return {"bucket": name, "applied": apply, "changes": changes}


if __name__ == "__main__":
    try:
        payload = json.load(sys.stdin)
        print(json.dumps(provision(payload["profile"], payload["apply"])))
    except Exception as exc:
        # Do not echo midclt responses: they may contain credentials.
        print("S3 provisioning failed: " + (str(exc) if isinstance(exc, ValueError) else
                                             type(exc).__name__), file=sys.stderr)
        sys.exit(1)
