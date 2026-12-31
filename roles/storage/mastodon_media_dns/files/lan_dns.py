#!/usr/bin/env python3
"""Add a single split-horizon A record and advance the zone serial."""
import ipaddress
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

path = Path(sys.argv[1])
zone, hostname, address = sys.argv[2:]
assert hostname.endswith("." + zone)
assert ipaddress.ip_address(address).version == 4
text = path.read_text()
fqdn = hostname.rstrip(".") + "."
short = hostname.removesuffix("." + zone)
line = f"{fqdn} 300 IN A {address}"
records = [x for x in text.splitlines() if x.split() and x.split()[0] in (fqdn, short)]
if records:
    assert records == [line], "Conflicting existing split DNS record"
    print("unchanged")
    sys.exit(0)
pattern = r"(?<=\(\n)(\s*)(\d+)(?=\s)"
matches = list(re.finditer(pattern, text))
assert len(matches) == 1, "Cannot identify zone serial"
serial = int(matches[0][2])
candidate = re.sub(pattern, lambda m: m[1] + str(serial + 1), text, count=1).rstrip("\n") + "\n" + line + "\n"
backup = path.with_name(path.name + ".pre-mastodon-media-" + str(int(time.time())))
backup.write_text(text)
backup.chmod(0o600)
st = path.stat()
with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w") as f:
    f.write(candidate)
    f.flush()
    os.fsync(f.fileno())
    os.fchmod(f.fileno(), st.st_mode & 0o777)
    os.fchown(f.fileno(), st.st_uid, st.st_gid)
subprocess.run(["named-checkzone", zone, f.name], check=True, stdout=subprocess.DEVNULL)
os.replace(f.name, path)
subprocess.run(["rndc", "reload", zone], check=True, stdout=subprocess.DEVNULL)
print("changed " + str(backup))
