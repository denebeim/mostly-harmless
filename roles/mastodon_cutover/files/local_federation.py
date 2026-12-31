#!/usr/bin/env python3
"""Converge exactly one DMZ IP on both named guests without exposing dotenv."""
import ipaddress, json, subprocess, sys

site, local_domain, address = sys.argv[1:]
ip=ipaddress.ip_address(address)
assert ip.version==4 and ip.is_private
guest_script = r'''
import os, re, subprocess, sys, tempfile, time
from pathlib import Path
host, domain, address, mode = sys.argv[1:]
assert subprocess.check_output(["hostname","-f"],text=True).strip()==host
path=Path("/home/mastodon/.env.production" if mode=="compose" else "/home/mastodon/live/.env.production")
assert path.is_file() and not path.is_symlink()
text=path.read_text()
assert re.search(r"(?m)^LOCAL_DOMAIN="+re.escape(domain)+r"$",text)
line="ALLOWED_PRIVATE_ADDRESSES="+address+"/32"
existing=re.findall(r"(?m)^ALLOWED_PRIVATE_ADDRESSES=.*$",text)
assert existing in ([],[line]),"Unexpected existing private-address allowance; review before modifying"
if existing==[line]:
    print("unchanged "+host)
    sys.exit(0)
st=path.stat()
recovery=Path("/root/mastodon-local-federation-recovery")
recovery.mkdir(mode=0o700,exist_ok=True)
assert recovery.is_dir() and not recovery.is_symlink() and recovery.stat().st_mode&0o777==0o700
backup=recovery/(path.name+"."+str(time.time_ns()))
fd=os.open(backup,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
with os.fdopen(fd,"w") as f:f.write(text);f.flush();os.fsync(f.fileno())
def install(content,permissions):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,mode="w") as f:
        f.write(content);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),permissions);os.fchown(f.fileno(),st.st_uid,st.st_gid)
    os.replace(f.name,path)
def restart():
    if mode=="compose":
        subprocess.run(["docker","compose","up","-d","--no-deps","--wait","--wait-timeout","130","web","sidekiq","streaming"],cwd=path.parent,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    else:
        subprocess.run(["systemctl","restart","mastodon-web","mastodon-sidekiq","mastodon-streaming"],check=True)
def health():
    if mode=="compose":
        command=["curl","-fsS","--max-time","5","-H","Host:"+domain,"-H","X-Forwarded-Proto:https","http://127.0.0.1:3000/health"]
    else:
        command=["curl","-kfsS","--max-time","5","--resolve",domain+":443:127.0.0.1","https://"+domain+"/health"]
    for _ in range(20):
        r=subprocess.run(command,capture_output=True,text=True)
        if r.returncode==0 and r.stdout.strip()=="OK":return
        time.sleep(2)
    raise RuntimeError("Local health check failed")
try:
    install(text.rstrip("\n")+"\n"+line+"\n",0o600)
    restart()
    health()
except Exception:
    install(text,st.st_mode&0o777)
    restart()
    raise
print("changed "+host+"; protected backup "+str(backup))
'''
# New first, then legacy. Do not read or transfer dotenv contents.
for vmid, host, domain, mode in ((315,"mastodon."+local_domain,site,"compose"),
                               (311,"mastodon-legacy."+local_domain,"mastodon."+site,"native")):
    result=json.loads(subprocess.check_output(["qm","guest","exec",str(vmid),"--timeout","240","--","/usr/bin/python3","-c",guest_script,host,domain,address,mode],text=True))
    if not result.get("exited") or result.get("exitcode")!=0:
        # Do not repeat an ambiguous guest execution.
        print("Guest federation update failed or incomplete on VM "+str(vmid),file=sys.stderr)
        print(json.dumps({k:result.get(k) for k in ("exitcode","exited","pid")}),file=sys.stderr)
        sys.exit(1)
    print(result["out-data"].strip())
