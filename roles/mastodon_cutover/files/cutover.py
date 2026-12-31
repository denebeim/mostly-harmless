#!/usr/bin/env python3
"""Split an existing legacy/root route, validate both actors and restore on failure."""
import copy, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
import yaml

path = Path(sys.argv[1])
domain, legacy, legacy_backend, backend = sys.argv[2:]
assert re.fullmatch(r"[a-z0-9.-]+", domain)
assert legacy == "mastodon." + domain
assert re.fullmatch(r"http://[a-z0-9.-]+:8080", backend)
assert re.fullmatch(r"https://[a-z0-9.-]+", legacy_backend)
text = path.read_text()
original = yaml.safe_load(text)
expected = copy.deepcopy(original)
routers, services = expected["http"]["routers"], expected["http"]["services"]
name = "mastodon-root"
old = routers["mastodon"]
assert services["mastodon"]["loadBalancer"]["servers"] == [{"url": legacy_backend}]
legacy_rule = f"Host(`{legacy}`)"
combined_rule = f"{legacy_rule}||Host(`{domain}`)"
root_router = copy.deepcopy(old)
root_router.update(rule=f"Host(`{domain}`)", service=name)
root_service = {"loadBalancer": {"servers": [{"url": backend}], "passHostHeader": True}}
def webfinger(host):
    url = f"https://{host}/.well-known/webfinger?resource=acct:denebeim@{host}"
    raw = subprocess.check_output(["curl", "-fsS", "--max-time", "10",
        "--resolve", f"{host}:443:127.0.0.1", url])
    x = json.loads(raw)
    assert x["subject"] == f"acct:denebeim@{host}"
    actor_url = next(v["href"] for v in x["links"] if v["rel"] == "self")
    # Mastodon 5 uses opaque actor URLs, unlike 4.5. Verify the dereferenced
    # actor itself, including its canonical id and username, not a guessed path.
    if host == legacy:
        assert actor_url == f"https://{host}/users/denebeim"
    else:
        assert re.fullmatch(rf"https://{re.escape(host)}/ap/users/[0-9]+", actor_url)
    raw = subprocess.check_output(["curl", "-sS", "--max-time", "10",
        "--resolve", f"{host}:443:127.0.0.1", "-H", "Accept: application/activity+json",
        "-w", "\n%{http_code}", actor_url], text=True)
    body, status = raw.rsplit("\n", 1)
    actor = json.loads(body)
    if status == "200":
        assert actor["id"] == actor_url and actor["preferredUsername"] == "denebeim"
    else:
        # v5 may require signed actor GET. Verify the exact expected challenge
        # and independently compare the public account lookup to WebFinger.
        assert host == domain and status == "401" and actor.get("error") == "Request not signed"
        account = json.loads(subprocess.check_output(["curl", "-fsS", "--max-time", "10",
            "--resolve", f"{host}:443:127.0.0.1",
            f"https://{host}/api/v1/accounts/lookup?acct=denebeim"]))
        assert account["uri"] == actor_url and account["username"] == "denebeim"
def verify():
    for _ in range(20):
        try:
            webfinger(domain)
            webfinger(legacy)
            return
        except (subprocess.CalledProcessError, AssertionError, ValueError, KeyError):
            time.sleep(2)
    raise RuntimeError("Both WebFinger identities did not verify")
if name in routers or name in services:
    assert old["rule"] == legacy_rule and routers[name] == root_router and services[name] == root_service
    verify()
    print("unchanged")
    sys.exit(0)
assert old["rule"] == combined_rule, "Existing router differs; refuse unrelated change"
old["rule"] = legacy_rule
routers[name] = root_router
services[name] = root_service
assert text.count(combined_rule) == 1 and text.count("\n  services:\n") == 1
candidate = text.replace(combined_rule, legacy_rule, 1)
router_yaml = yaml.safe_dump({name:root_router}, sort_keys=False).rstrip("\n")
service_yaml = yaml.safe_dump({name:root_service}, sort_keys=False).rstrip("\n")
router_yaml = "\n" + "\n".join("    "+line for line in router_yaml.splitlines()) + "\n"
service_yaml = "\n" + "\n".join("    "+line for line in service_yaml.splitlines()) + "\n"
anchor = "\n  services:\n"
candidate = candidate.replace(anchor,router_yaml+anchor,1)
start = candidate.index(anchor)+len(anchor)
match = re.search(r"^[^ \n]",candidate[start:],re.M)
end = start+match.start() if match else len(candidate)
candidate = candidate[:end].rstrip("\n")+"\n"+service_yaml+candidate[end:]
assert yaml.safe_load(candidate)==expected, "Cutover would modify unrelated configuration"
st=path.stat()
backup=path.with_name(path.name+".pre-root-cutover-"+str(int(time.time())))
backup.write_text(text); backup.chmod(0o600)
def install(value):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,mode="w") as f:
        f.write(value);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),st.st_mode&0o777);os.fchown(f.fileno(),st.st_uid,st.st_gid)
    os.replace(f.name,path)
try:
    install(candidate)
    subprocess.run(["docker","restart","traefik"],check=True,stdout=subprocess.DEVNULL)
    verify()
except Exception:
    install(text)
    subprocess.run(["docker","restart","traefik"],check=True,stdout=subprocess.DEVNULL)
    raise
print("changed "+str(backup))
