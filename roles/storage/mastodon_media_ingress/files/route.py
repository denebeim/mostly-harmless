#!/usr/bin/env python3
"""Add one media route, preserving every unrelated Traefik setting."""
import copy
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import yaml

path = Path(sys.argv[1])
host, backend = sys.argv[2:]
assert re.fullmatch(r"[a-z0-9.-]+", host)
assert re.fullmatch(r"http://[a-z0-9.-]+:8081", backend)
text = path.read_text()
original = yaml.safe_load(text)
expected = copy.deepcopy(original)
http = expected["http"]
name = "mastodon-media"
router = {"entryPoints": ["https"], "rule": f"Host(`{host}`)", "tls": {}, "service": name}
service = {"loadBalancer": {"servers": [{"url": backend}], "passHostHeader": True}}
for mapping, value in ((http["routers"], router), (http["services"], service)):
    if name in mapping and mapping[name] != value:
        raise SystemExit("Conflicting existing media route")
if name in http["routers"] and name in http["services"]:
    print("unchanged")
    sys.exit(0)
if name in http["routers"] or name in http["services"]:
    raise SystemExit("Partially configured media route")
http["routers"][name], http["services"][name] = router, service
anchor = "\n  services:\n"
assert text.count(anchor) == 1
router_block = f'''
    {name}:
      entryPoints:
        - "https"
      rule: "Host(`{host}`)"
      tls: {{}}
      service: {name}
'''
service_block = f'''
    {name}:
      loadBalancer:
        servers:
          - url: "{backend}"
        passHostHeader: true
'''
candidate = text.replace(anchor, router_block + anchor)
start = candidate.index(anchor) + len(anchor)
match = re.search(r"^[^ \n]", candidate[start:], re.M)
end = start + match.start() if match else len(candidate)
candidate = candidate[:end].rstrip("\n") + "\n" + service_block + candidate[end:]
assert yaml.safe_load(candidate) == expected, "Unrelated configuration change"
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
os.replace(f.name, path)
print("changed " + str(backup))
