#!/usr/bin/env python3
"""Narrow Proxmox operations for owned golden templates and disposable clones."""
import hashlib
import base64
import ipaddress
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import unquote

MARKER = "deepthot-golden-v1"

CONSOLE_READER = r"""import socket,time,sys
from pathlib import Path
vmid=int(sys.argv[1]);target=Path(sys.argv[2]);deadline=time.monotonic()+600
sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);sock.settimeout(1)
while time.monotonic()<deadline:
 try:sock.connect('/var/run/qemu-server/'+str(vmid)+'.serial0');break
 except (FileNotFoundError,ConnectionRefusedError):time.sleep(.1)
else:raise SystemExit('Console did not appear')
size=0
with target.open('wb') as output:
 while time.monotonic()<deadline:
  try:
   data=sock.recv(16384)
   if not data:break
   if size<4*1024**2:output.write(data);output.flush();size+=len(data)
  except TimeoutError:pass
sock.close()
"""



def call(*args, check=True):
    try:
        result = subprocess.run([str(a) for a in args], text=True, shell=False, capture_output=True, timeout=840)
    except subprocess.TimeoutExpired as error:
        raise TimeoutError("Publisher command timed out: " + " ".join(str(a) for a in args[:3])) from error
    if check and result.returncode:
        raise RuntimeError(" ".join(str(a) for a in args[:3]) + ": " + result.stderr + result.stdout)
    return result


def config(vmid):
    result = call("qm", "config", vmid, check=False)
    if result.returncode:
        if "does not exist" in result.stderr + result.stdout:
            return None
        raise RuntimeError(result.stderr + result.stdout)
    values = dict(line.split(": ", 1) for line in result.stdout.splitlines() if ": " in line)
    if "description" in values:
        values["description"] = unquote(values["description"])
    return values


def owner(vmid, key, kind):
    cfg = config(vmid)
    if not cfg:
        raise ValueError("VM does not exist")
    description = json.loads(cfg.get("description", "{}"))
    if description.get("owner") != MARKER or description.get("key") != key or description.get("kind") != kind:
        raise ValueError("VM ownership mismatch; refusing operation")
    return cfg


def guest(vmid, command, timeout=180):
    reply = call("qm", "guest", "exec", vmid, "--timeout", timeout, "--", "/bin/bash", "-lc", command)
    return json.loads(reply.stdout)


def bootstrap_access():
    keyfile = Path("/etc/deepthot-images/bootstrap.pub")
    keys = keyfile.read_text().strip()
    fingerprints=[]
    for line in keys.splitlines():
        parts=line.split()
        if len(parts)<2 or not parts[0].startswith(("ssh-","ecdsa-")):
            raise ValueError("Invalid bootstrap public key")
        raw=base64.b64decode(parts[1],validate=True)
        fingerprints.append("SHA256:"+base64.b64encode(hashlib.sha256(raw).digest()).decode().rstrip("="))
    if not fingerprints:
        raise ValueError("No site bootstrap public keys")
    return keyfile,keys,fingerprints


def volume_slots(cfg):
    return {slot:value.split(",")[0] for slot,value in cfg.items()
            if re.fullmatch(r"(?:scsi|sata|ide|virtio|unused)\d+",slot)}


def remove_unused(vmid, volumes):
    # Re-read slots after restoring/attaching disks: Proxmox may renumber unusedN.
    for slot,volume in volume_slots(config(vmid)).items():
        if slot.startswith("unused") and volume in volumes:
            call("qm","disk","unlink",vmid,"--idlist",slot,"--force",1)


def replace_disk(vmid, data, existing, description):
    old_drive=existing["scsi0"]
    baseline=set(volume_slots(existing).values())
    previous=json.loads(existing["description"]).get("previous_volume")
    description["previous_volume"]=old_drive.split(",")[0]
    if previous:
        description["retire_volume"]=previous
    try:
        call("qm","set",vmid,"--scsi0",data["storage"]+":0,import-from="+data["path"]+",discard=on,format=qcow2")
        call("qm","template",vmid,"--disk","scsi0")
        keyfile,_,_=bootstrap_access()
        call("qm","set",vmid,"--description",json.dumps(description),"--sshkeys",keyfile)
    except Exception:
        # Capture imported volumes before restoring the old drive. Never delete a
        # pre-existing disk, including the older retained fallback.
        imported=set(volume_slots(config(vmid)).values())-baseline
        call("qm","set",vmid,"--scsi0",old_drive,"--description",existing["description"])
        remove_unused(vmid,imported)
        raise
    finish_retirement(vmid,description)


def finish_retirement(vmid, description):
    previous=description.get("retire_volume")
    if previous:
        remove_unused(vmid,{previous})
        description.pop("retire_volume")
        call("qm","set",vmid,"--description",json.dumps(description))


def main(data):
    action = data["action"]
    vmid = int(data["vmid"])
    key = data["key"]
    if not (1000 <= vmid < 1300 or 81000 <= vmid < 81300 or 181000 <= vmid < 181300 or 201000 <= vmid < 201300) or not all(c.isalnum() or c == "-" for c in key):
        raise ValueError("Invalid image identity")
    if action == "check-candidate":
        cfg=owner(vmid,key,"template")
        if vmid < 200000 or cfg.get("template")!="1" or json.loads(cfg["description"]).get("sha256")!=data["sha256"]:
            raise ValueError("Candidate does not match the prepared artifact")
        return {"status":"candidate-matches","vmid":vmid}
    if action == "template":
        existing=config(vmid)
        if existing is not None:
            if data.get("resume_candidate") and vmid >= 200000:
                cfg=owner(vmid,key,"template")
                if cfg.get("template")=="1" and json.loads(cfg["description"]).get("sha256")==data["sha256"]:
                    _,_,fingerprints=bootstrap_access()
                    return {"status":"existing","vmid":vmid,"bootstrap_fingerprints":fingerprints}
            raise ValueError("Template ID already exists; inspect before reuse")
        image = Path(data["path"]).resolve()
        expected = data["sha256"]
        if not image.is_relative_to("/mnt/pve/heartogold/deepthot-images"):
            raise ValueError("Unexpected image location")
        h = hashlib.sha256()
        with image.open("rb") as stream:
            for chunk in iter(lambda: stream.read(8*1024*1024), b""):
                h.update(chunk)
        if h.hexdigest() != expected:
            raise ValueError("Transferred image checksum mismatch")
        keyfile,keys,fingerprints = bootstrap_access()
        description = json.dumps({"owner": MARKER, "kind": "template", "key": key, "sha256": expected})
        call("qm", "create", vmid, "--name", "deepthot-" + key + ("-candidate" if vmid >= 200000 else ""), "--ostype", "l26",
             "--memory", data["memory_mib"], "--cores", 1, "--cpu", "host",
             "--bios", "ovmf", "--machine", "q35", "--efidisk0",
             data["storage"] + ":0,efitype=4m,pre-enrolled-keys=0,format=qcow2",
             "--net0", "virtio,bridge=" + data["bridge"], "--serial0", "socket", "--vga", "serial0",
             "--scsihw", "virtio-scsi-single", "--agent", "enabled=1,fstrim_cloned_disks=1",
             "--scsi1", data["storage"] + ":cloudinit", "--ciuser", "ansible", "--ciupgrade", 1,
             "--citype", "nocloud", "--sshkeys", keyfile, "--ipconfig0", "ip=dhcp", "--nameserver", data["dns"],
             "--searchdomain", data["search_domain"], "--tags", "deepthot-golden",
             "--description", description, "--scsi0",
             data["storage"] + ":0,import-from=" + str(image) + ",discard=on,format=qcow2",
             "--boot", "order=scsi0")
        call("qm", "template", vmid)
        return {"status": "created", "vmid": vmid, "bootstrap_fingerprints": fingerprints}
    if action == "clone":
        source_config=owner(data["template_id"], key, "template")
        running = json.loads(call("pvesh", "get", "/cluster/resources", "--type", "vm", "--output-format", "json").stdout)
        if any(v.get("status") == "running" and ("deepthot-golden-test" in v.get("tags", "").split(";") or v.get("name", "").startswith("golden-test-")) for v in running):
            raise ValueError("Another golden-image test guest is already running")
        available = next(int(line.split()[1])*1024 for line in Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:"))
        if available < (int(data["memory_mib"])+2048)*1024**2:
            raise ValueError("Insufficient hypervisor memory headroom for the test guest")
        if config(vmid):
            raise ValueError("Test ID already exists; inspect before reuse")
        description = json.dumps({"owner": MARKER, "kind": "test", "key": key})
        # The clone is identifiable as a test even if the next command fails.
        call("qm", "clone", data["template_id"], vmid, "--full", 1,
             "--storage", data["storage"], "--format", "qcow2", "--name", data["name"],
             "--description", description)
        keyfile = Path("/run") / ("deepthot-golden-" + str(vmid) + ".pub")
        public_key=data.get("public_key")
        if data.get("extra_public_key"):
            public_key=unquote(source_config.get("sshkeys",""))+"\n"+data["extra_public_key"]
        if public_key:
            keyfile.write_text(public_key)
        try:
            options = ["qm", "set", vmid, "--description", description, "--tags", "deepthot-golden-test",
                       "--memory", data["memory_mib"], "--ciupgrade", 0]
            if public_key:
                options += ["--sshkeys", keyfile]
            call(*options)
        finally:
            keyfile.unlink(missing_ok=True)
        call("qm", "resize", vmid, "scsi0", str(data["disk_gib"]) + "G")
        directory=Path("/run/deepthot-image-consoles")
        directory.mkdir(mode=0o700,exist_ok=True)
        console=directory/(str(vmid)+".log")
        console.write_bytes(b"")
        console.chmod(0o600)
        subprocess.Popen([sys.executable,"-c",CONSOLE_READER,str(vmid),str(console)],
            shell=False,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
            start_new_session=True,close_fds=True)
        call("qm", "start", vmid)
        return {"status": "started", "vmid": vmid}
    if action == "mark-accepted":
        cfg = owner(vmid, key, "template")
        description = json.loads(cfg["description"])
        description["validated"] = True
        call("qm", "set", vmid, "--description", json.dumps(description))
        return {"status": "validated", "vmid": vmid}
    if action == "delete-candidate":
        if vmid >= 200000 and config(vmid) is None:
            return {"status": "candidate-already-removed", "vmid": vmid}
        cfg = owner(vmid, key, "template")
        if vmid < 200000 or not (json.loads(cfg["description"]).get("validated") or data.get("discard_failed")):
            raise ValueError("Only validated candidate templates can be removed")
        call("qm", "destroy", vmid, "--purge", 1, "--destroy-unreferenced-disks", 1)
        return {"status": "candidate-removed", "vmid": vmid}
    if action == "promote":
        candidate = owner(data["candidate_id"], key, "template")
        description = json.loads(candidate["description"])
        if not description.get("validated"):
            raise ValueError("Candidate has not passed clone acceptance")
        prepared = Path(data["path"]).resolve()
        if not prepared.is_relative_to("/mnt/pve/heartogold/deepthot-images"):
            raise ValueError("Unexpected promotion source")
        with prepared.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != description["sha256"]:
                raise ValueError("Promotion image differs from tested candidate")
        existing = config(vmid)
        if existing:
            owner(vmid, key, "template")
            current=json.loads(existing["description"])
            if current.get("sha256")==description["sha256"]:
                # A prior connected SSH call may have finished after the client timed out.
                if existing.get("template")!="1":
                    call("qm","template",vmid)
                finish_retirement(vmid,current)
            else:
                replace_disk(vmid,data,existing,description)
        else:
            call("qm", "clone", data["candidate_id"], vmid, "--full", 1,
                 "--storage", data["storage"], "--format", "qcow2", "--name", "deepthot-" + key,
                 "--description",json.dumps(description))
            call("qm", "set", vmid, "--description", json.dumps(description), "--tags", "deepthot-golden")
            call("qm", "template", vmid)
        call("qm","set",vmid,"--ciupgrade",1)
        return {"status": "promoted", "vmid": vmid}
    owner(vmid, key, "test")
    if action == "console-keys":
        path=Path("/run/deepthot-image-consoles")/(str(vmid)+".log")
        text=path.read_text(errors="replace") if path.exists() else ""
        keys=sorted(set("ssh-ed25519 "+key for key in re.findall(r"ssh-ed25519\s+([A-Za-z0-9+/]+={0,2})",text)))
        return {"keys":keys}
    if action == "ready":
        result = call("qm", "agent", vmid, "ping", check=False)
        if result.returncode:
            return {"ready": False, "agent_ready": False}
        interfaces = json.loads(call("qm", "agent", vmid, "network-get-interfaces").stdout)
        addresses = [a["ip-address"] for n in interfaces for a in n.get("ip-addresses", [])
                     if a.get("ip-address-type") == "ipv4"
                     and ipaddress.ip_address(a["ip-address"]) in ipaddress.ip_network("192.168.42.0/24")]
        return {"ready": bool(addresses), "agent_ready": True, "addresses": addresses}
    if action == "exec":
        return guest(vmid, data["command"], data.get("timeout", 180))
    if action == "grow":
        call("qm", "resize", vmid, "scsi0", "+2G")
        return {"status":"disk-grown","vmid":vmid}
    if action == "delete":
        call("qm", "stop", vmid)
        call("qm", "destroy", vmid, "--purge", 1, "--destroy-unreferenced-disks", 1)
        return {"status": "deleted", "vmid": vmid}
    raise ValueError("Unsupported operation")


if __name__ == "__main__":
    print(json.dumps(main(json.loads(sys.argv[1]))))
