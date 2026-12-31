#!/usr/bin/env python3
"""Reconcile one native OIDC client and bind the existing Mastodon owner."""
import json, os, shlex, stat, subprocess, sys
from pathlib import Path
p=json.load(sys.stdin)
basedir=Path(__file__).resolve().parents[1]
files=basedir/"roles/mastodon_cutover/files"
idpcode="DOMAIN="+repr(p["domain"])+"\nUSERNAME="+repr(p["username"])+"\n"+(files/"authentik_oidc.py").read_text()
guest="docker exec authentik-next-server-1 ak shell -c "+shlex.quote(idpcode)
res=json.loads(subprocess.check_output(["ssh","-o","BatchMode=yes","root@"+p["hypervisor"],
                        "qm guest exec "+str(p["idp_vmid"])+" --timeout 60 -- /bin/sh -c "+shlex.quote(guest)],
                        text=True,timeout=80))
assert res.get("exited") and res.get("exitcode")==0,"OIDC provider reconcile failed; inspect nonsecret state"
line=next(x for x in res["out-data"].splitlines() if x.startswith("OIDC_RESULT="))
result=json.loads(line.split("=",1)[1])
changed=result.pop("changed")
assert result["username"]==p["username"]
path=Path(p["credentials_file"])
path.parent.mkdir(mode=0o700,exist_ok=True)
assert stat.S_IMODE(path.parent.stat().st_mode)==0o700
if path.exists():
    assert path.is_file() and not path.is_symlink() and stat.S_IMODE(path.stat().st_mode)==0o600
    assert json.loads(path.read_text())==result,"Existing saved OIDC credentials differ; no rotation"
else:
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w") as f:json.dump(result,f);f.flush();os.fsync(f.fileno())
    changed=True
cfg=result|{k:p[k] for k in ("domain","guest_hostname","actor_id","issuer")}
cmd=["ssh","-F","/dev/null","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes",
     "-o","UserKnownHostsFile="+p["known_hosts"],"ansible@"+p["guest_ip"],
     "sudo -n /usr/bin/python3 -c "+shlex.quote((files/"configure_oidc_guest.py").read_text())]
run=subprocess.run(cmd,input=json.dumps(cfg),text=True,capture_output=True,timeout=400)
assert run.returncode==0,"Guest OIDC configuration or restart failed; inspect service health"
changed=changed or run.stdout.startswith("changed ")
print(json.dumps({"changed":changed,"provider":"mastodon","owner":p["username"],"actor_preserved":True}))
