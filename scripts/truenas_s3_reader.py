#!/usr/bin/env python3
"""Ensure one private read-only application bucket principal; never rotate keys."""
import json
import os
from pathlib import Path
import stat
import sys
from truenas_storage import Middleware, require


def ensure(p, apply):
    m = Middleware(p)
    require(m.call("system.info")["hostname"] == p["hostname"], "Wrong appliance")
    require(m.call("system.info")["version"].startswith("27."), "Native S3 requires TrueNAS 27")
    bucket = m.find("sharing.s3", {"name": p["bucket_name"]})
    require(bucket and bucket["owner"] == p["bucket_owner"] and
            bucket["dataset"] == p["bucket_dataset"], "Unexpected bucket")
    reader = p["reader"]
    key = m.find("s3.accesskey", {"name": reader})
    user = m.find("user", {"username": reader})
    path = Path(p["reader_credentials_file"]).expanduser()
    require(path.is_absolute(), "Absolute private credentials path required")
    require((key is not None) == path.exists(), "Existing key/credential file mismatch")
    if key:
        require(key["username"] == reader and not key["manage_buckets"], "Unexpected access-key scope")
        require(path.is_file() and not path.is_symlink() and stat.S_IMODE(path.stat().st_mode) == 0o600,
                "Require a regular private credential file")
        require(json.loads(path.read_text())["access_key"] == key["access_key"], "Key mismatch")
    if user:
        require(user["password_disabled"] and not user["smb"] and not user.get("roles")
                and not user.get("sshpubkey") and not user.get("sudo_commands")
                and not user.get("sudo_commands_nopasswd"), "Existing reader is not isolated")
    expected = [{"principal_type": "USER", "xid": user["uid"], "access": "READONLY"}] if user else []
    actual_grants = [{k: g[k] for k in ("principal_type", "xid", "access")} for g in bucket["grants"]]
    require(actual_grants in ([], expected), "Unexpected existing bucket grants")
    require(not m.call("s3.config")["global_grants"], "Refusing shared global grants")
    changes = []
    if not user:
        changes.append("create isolated reader")
        if apply:
            user = m.call("user.create", {"username": reader, "full_name": p["bucket_name"] + " public media reader",
                                          "group_create": True, "password_disabled": True, "smb": False,
                                          "shell": "/usr/sbin/nologin"})
            expected = [{"principal_type": "USER", "xid": user["uid"], "access": "READONLY"}]
    if actual_grants != expected or not user:
        changes.append("grant bucket reader")
        if apply:
            m.call("sharing.s3.update", bucket["id"], {"grants": expected})
    if not key:
        changes.append("create reader key")
        if apply:
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            require(stat.S_IMODE(path.parent.stat().st_mode) == 0o700, "Require 0700 credentials directory")
            k = m.call("s3.accesskey.create", {"name": reader, "username": reader, "manage_buckets": False})
            with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
                json.dump({"access_key": k["access_key"], "secret": k["secret"]}, f)
                f.flush()
                os.fsync(f.fileno())
    return {"changes": changes}


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin)
        print(json.dumps(ensure(data["profile"], data["apply"])))
    except Exception as e:
        print("Reader setup failed: " + (str(e) if isinstance(e, ValueError) else type(e).__name__), file=sys.stderr)
        sys.exit(1)
