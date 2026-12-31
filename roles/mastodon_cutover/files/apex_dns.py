#!/usr/bin/env python3
"""Change only the root A record in split DNS; preserve MX/TXT and public DNS."""
import ipaddress, os, re, subprocess, sys, tempfile, time
from pathlib import Path
path=Path(sys.argv[1]); domain,address=sys.argv[2:]
assert ipaddress.ip_address(address).version==4
text=path.read_text()
pattern=rf"(?m)^({re.escape(domain)}\.\s+\d+\s+IN\s+A\s+)([0-9.]+)(\s*)$"
matches=list(re.finditer(pattern,text))
assert len(matches)==1,"Expected exactly one existing apex A record"
old=matches[0][2]
if old==address:
    print("unchanged");sys.exit(0)
# Refuse to replace any other LAN destination. Public DNS remains untouched.
public=subprocess.check_output(["dig","+short","@1.1.1.1",domain,"A"],text=True).splitlines()
assert old in public and not ipaddress.ip_address(old).is_private,"Existing apex does not match public WAN record"
candidate=re.sub(pattern,lambda m:m[1]+address+m[3],text,count=1)
serial_pattern=r"(?<=\(\n)(\s*)(\d+)(?=\s)"
serial=list(re.finditer(serial_pattern,candidate));assert len(serial)==1
candidate=re.sub(serial_pattern,lambda m:m[1]+str(int(m[2])+1),candidate,count=1)
st=path.stat();backup=path.with_name(path.name+".pre-root-cutover-"+str(int(time.time())))
backup.write_text(text);backup.chmod(0o600)
with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,mode="w") as f:
    f.write(candidate);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),st.st_mode&0o777);os.fchown(f.fileno(),st.st_uid,st.st_gid)
subprocess.run(["named-checkzone",domain,f.name],check=True,stdout=subprocess.DEVNULL)
os.replace(f.name,path)
subprocess.run(["rndc","reload",domain],check=True,stdout=subprocess.DEVNULL)
subprocess.run(["pihole","reloaddns"],check=True,stdout=subprocess.DEVNULL)
print("changed "+str(backup))
