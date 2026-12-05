#!/usr/bin/env python3
"""Import prepared templates and exercise real disposable Proxmox clones."""
import argparse
import datetime as dt
import json
import math
import os
import re
import ipaddress
from pathlib import Path
import shlex
import shutil
import tempfile
import subprocess
import time

from golden_images import ROOT, atomic_json, digest, run, selected

GROW_ROOT = """set -eu
uuid=$(findmnt -n -o UUID /)
[ -n "$uuid" ]
root=$(readlink -f "$(findfs UUID="$uuid")")
partition=$(basename "$root")
parent=$(lsblk -n -o PKNAME "$root" | head -1)
number=$(cat "/sys/class/block/$partition/partition")
growpart "/dev/$parent" "$number"
fstype=$(findmnt -n -o FSTYPE /)
case "$fstype" in
  ext4) resize2fs "$root" ;;
  xfs) xfs_growfs / ;;
  *) echo "Unsupported root filesystem: $fstype" >&2; exit 1 ;;
esac
df -B1 --output=size /
"""

SSH_SESSIONS = {}


def execute(catalog,image,vmid,command,timeout=180):
    print("SSH CHECK",image["key"],vmid,flush=True)
    session=SSH_SESSIONS[vmid]
    result=subprocess.run(session+["sudo -n /bin/bash -lc "+shlex.quote(command)],
        shell=False, capture_output=True,text=True,timeout=timeout)
    return {"exitcode":result.returncode,"out-data":result.stdout,"err-data":result.stderr}


def prepare_ssh(catalog,image,vmid,address,private,directory):
    address=str(ipaddress.IPv4Address(address))
    if ipaddress.ip_address(address) not in ipaddress.ip_network("192.168.42.0/24"):
        raise ValueError("Test SSH address must be on the controlled LAN")
    deadline=time.monotonic()+180
    known=directory/("known-hosts-"+str(vmid))
    while time.monotonic()<deadline:
        trusted=remote(catalog,dict(action="console-keys",key=image["key"],vmid=vmid))["keys"]
        scanned=subprocess.run(["ssh-keyscan","-T","5","-t","ed25519",address],text=True,shell=False, capture_output=True,timeout=15)
        matches=[line for line in scanned.stdout.splitlines() if len(line.split())>=3 and " ".join(line.split()[1:3]) in trusted]
        if matches:
            known.write_text("\n".join(matches)+"\n")
            SSH_SESSIONS[vmid]=["ssh","-F","/dev/null","-i",str(private),"-o","IdentitiesOnly=yes",
                "-o","BatchMode=yes","-o","ConnectTimeout=15","-o","StrictHostKeyChecking=yes",
                "-o","UserKnownHostsFile="+str(known),"ansible@"+address]
            return
        time.sleep(3)
    raise TimeoutError("SSH host key did not match the controlled VM console")


PACKAGE_REPORT = r"""python3 - <<'PY'
import json, pathlib, subprocess, shutil, hashlib, base64


def cmd(*args):
    r = subprocess.run(args, text=True, shell=False, capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr + r.stdout)
    return r.stdout.strip()


packages = [
    'qemu-guest-agent',
    'emacs-nox',
    'cloud-init',
    'openssh-server',
    'sudo',
    'python3',
]
manager = 'dpkg-query' if shutil.which('dpkg-query') else 'rpm'
installed = {}

for p in packages:
    if manager == 'dpkg-query':
        installed[p] = cmd(
            'dpkg-query',
            '-W',
            '-f=' + chr(36) + '{Status} ' + chr(36) + '{Version}',
            p,
        )
        assert installed[p].startswith('install ok installed'), (p, installed[p])
    else:
        installed[p] = cmd('rpm', '-q', '--whatprovides', p)

auth = pathlib.Path('/home/ansible/.ssh/authorized_keys').read_text().splitlines()
fingerprints = [
    'SHA256:' + base64.b64encode(
        hashlib.sha256(base64.b64decode(line.split()[1])).digest()
    ).decode().rstrip('=')
    for line in auth
    if line.startswith(('ssh-', 'ecdsa-'))
]

print(json.dumps({
    'authorized_key_fingerprints': fingerprints,
    'hostname': cmd('hostname'),
    'machine_id': pathlib.Path('/etc/machine-id').read_text().strip(),
    'hardware_uuid': (
        pathlib.Path('/sys/class/dmi/id/product_uuid').read_text().strip()
    ),
    'ssh_host_key': (
        pathlib.Path('/etc/ssh/ssh_host_ed25519_key.pub').read_text().strip()
    ),
    'packages': installed,
    'emacs_version': cmd('emacs', '--batch', '--eval', '(princ emacs-version)'),
    'agent_state': cmd('systemctl', 'is-active', 'qemu-guest-agent'),
    'selinux_state': (
        cmd('getenforce') if shutil.which('getenforce') else 'not-installed'
    ),
    'root_bytes': int(cmd('df', '-B1', '--output=size', '/').splitlines()[-1]),
    'root_available_bytes': (
        int(cmd('df', '-B1', '--output=avail', '/').splitlines()[-1])
    ),
    'root_used_bytes': int(cmd('df', '-B1', '--output=used', '/').splitlines()[-1]),
    'efi_used_bytes': (
        int(cmd('df', '-B1', '--output=used', '/boot/efi').splitlines()[-1])
    ),
    'root_source': cmd('findmnt', '-n', '-o', 'SOURCE', '/'),
    'root_uuid': cmd('findmnt', '-n', '-o', 'UUID', '/'),
    'kernel_command_line': pathlib.Path('/proc/cmdline').read_text().strip(),
    'fstab': pathlib.Path('/etc/fstab').read_text(),
    'root_fstype': cmd('findmnt', '-n', '-o', 'FSTYPE', '/'),
    'os_release': pathlib.Path('/etc/os-release').read_text(),
    'memory': cmd('free', '-m'),
}))
PY"""


PACKAGE_INVENTORY = r"""python3 - <<'PKGPY'
import shutil,subprocess
if shutil.which('dpkg-query'):
 result=subprocess.run(['dpkg-query','-W','-f=${db:Status-Status}\t${Installed-Size}\t${Package}\t${Version}\n'],check=True,text=True,shell=False, capture_output=True)
 rows=[str(int(size or '0')*1024)+'\t'+name+'\t'+version for status,size,name,version in (line.split('\t') for line in result.stdout.splitlines()) if status=='installed']
else:
 result=subprocess.run(['rpm','-qa','--qf','%{SIZE}\t%{NAME}\t%{VERSION}-%{RELEASE}.%{ARCH}\n'],check=True,text=True,shell=False, capture_output=True)
 rows=result.stdout.splitlines()
print('package_payload_bytes\tpackage\tversion')
print('\n'.join(sorted(rows,key=lambda line:line.split('\t')[1])))
PKGPY"""


UPDATE_REPORT = r"""python3 - <<'PY'
import json,subprocess,shutil
if shutil.which('apt-get'):
 r=subprocess.run(['apt-get','-o','Acquire::ForceIPv4=true','-o','APT::Update::Error-Mode=any','-o','Acquire::http::Timeout=30','-o','Acquire::Retries=1','update'],text=True,shell=False, capture_output=True)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 r=subprocess.run(['apt-get','-s','dist-upgrade'],text=True,shell=False, capture_output=True)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 pending=[s for s in r.stdout.splitlines() if s.startswith('Inst ')]
else:
 r=subprocess.run(['dnf','-q','check-update','--refresh'],text=True,shell=False, capture_output=True)
 if r.returncode not in [0,100]:raise RuntimeError(r.stdout+r.stderr)
 pending=r.stdout.strip().splitlines() if r.returncode==100 else []
print(json.dumps({'pending':pending,'manager_returncode':r.returncode}))
PY"""


def ssh_command(catalog):
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?",catalog["host"]):
        raise ValueError("Invalid publisher hostname")
    command = ["ssh", "-F", "/dev/null", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15"]
    if os.environ.get("GOLDEN_SSH_KEY"):
        command += ["-i", os.environ["GOLDEN_SSH_KEY"], "-o", "IdentitiesOnly=yes",
                    "-o", "StrictHostKeyChecking=yes", "-o",
                    "UserKnownHostsFile=" + os.environ["GOLDEN_SSH_KNOWN_HOSTS"]]
    return command + ["root@" + catalog["host"]]


def remote(catalog, data):
    print("PROXMOX", data["action"], data["key"], data["vmid"], flush=True)
    command = ssh_command(catalog)
    if os.environ.get("GOLDEN_SSH_KEY"):
        payload = json.dumps(data) + "\n"
    else:
        command += ["python3 - " + shlex.quote(json.dumps(data))]
        payload = (ROOT / "scripts/golden_proxmox.py").read_text()
    timeout = 60 if data["action"] in ["ready", "console-keys"] else 900
    try:
        result = subprocess.run(command, input=payload, shell=False, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        raise TimeoutError(f"Publisher {data['action']} for {data['key']} VM {data['vmid']} timed out after {timeout}s; inspect remote state before resuming") from error
    if result.returncode:
        raise RuntimeError(result.stderr + result.stdout)
    return json.loads(result.stdout)


def upload(catalog, key, source, expected, target):
    publisher = ssh_command(catalog)
    if not os.environ.get("GOLDEN_SSH_KEY"):
        run(*publisher, "mkdir -p " + shlex.quote(str(Path(target).parent)), timeout=60)
        run("scp", "-F", "/dev/null", "-o", "BatchMode=yes", source,
            "root@" + catalog["host"] + ":" + target, timeout=900)
        return
    print("UPLOAD", key, source.stat().st_size, "bytes", flush=True)
    header = dict(action="upload",key=key,template_id=next(i["template_id"] for i in catalog["images"] if i["key"]==key),bytes=source.stat().st_size,sha256=expected)
    # Spool the framed upload so one timeout covers sending data and reading its reply.
    with tempfile.TemporaryFile() as payload:
        payload.write((json.dumps(header)+"\n").encode())
        with source.open("rb") as stream:
            shutil.copyfileobj(stream,payload,8*1024*1024)
        payload.seek(0)
        try:
            result = subprocess.run(ssh_command(catalog),stdin=payload,
                                    shell=False, capture_output=True,timeout=900)
        except subprocess.TimeoutExpired as error:
            raise TimeoutError(f"Publisher upload for {key} timed out after 900s") from error
        if result.returncode:
            raise RuntimeError(result.stderr.decode(errors="replace"))
        if json.loads(result.stdout)["status"] != "uploaded":
            raise RuntimeError("Upload was not confirmed")


def template(image, catalog, state, candidate=False):
    directory = state / image["key"]
    manifest = json.loads((directory / "manifest.json").read_text())
    source = directory / "prepared.qcow2"
    if digest(source) != manifest["prepared_sha256"]:
        raise ValueError("Prepared image changed")
    target = "/mnt/pve/heartogold/deepthot-images/" + image["key"] + "/prepared.qcow2"
    if manifest.get("candidate_template_id"):
        remote(catalog, dict(action="check-candidate",key=image["key"],
               vmid=manifest["candidate_template_id"],sha256=manifest["prepared_sha256"]))
        return manifest["template"]
    if not manifest.get("candidate_template_id"):
        upload(catalog,image["key"],source,manifest["prepared_sha256"],target)
    result = remote(catalog, dict(
        action="template", vmid=image["template_id"] + (200000 if candidate else 0), key=image["key"],
        resume_candidate=candidate,
        path=target, sha256=manifest["prepared_sha256"], memory_mib=image["memory_mib"],
        **{k:catalog[k] for k in ["storage","bridge","dns","search_domain"]},
    ))
    manifest.update(template=result, status="template-awaiting-tests")
    if candidate:
        manifest["candidate_template_id"] = result["vmid"]
    atomic_json(directory / "manifest.json", manifest)
    return result


def checked_exec(catalog, image, vmid, command, timeout=180):
    result = execute(catalog,image,vmid,command,timeout)
    if result.get("exitcode") != 0 or result.get("out-truncated") or result.get("err-truncated"):
        raise RuntimeError(json.dumps(result))
    return result.get("out-data", "")


def cloud_status(catalog, image, vmid, wait=False):
    command = "cloud-init status " + ("--wait " if wait else "") + "--format=json"
    result = execute(catalog,image,vmid,command,300 if wait else 30)
    if result.get("exitcode") not in [0,2]:
        raise RuntimeError(json.dumps(result))
    info = json.loads(result.get("out-data","{}"))
    if info.get("errors"):
        raise RuntimeError(json.dumps(info))
    recoverable = info.get("recoverable_errors",{})
    if set(recoverable) - {"DEPRECATED"}:
        raise RuntimeError(json.dumps(info))
    if wait and info.get("status") != "done":
        raise RuntimeError(json.dumps(info))
    return info


def test(image, catalog, state):
    directory = state / image["key"]
    manifest = json.loads((directory / "manifest.json").read_text())
    private = state / "test_ed25519"
    if not private.exists():
        run("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", private)
    public = private.with_suffix(".pub").read_text()
    disk_gib = math.ceil(manifest.get("prepared_virtual_size",manifest["upstream_virtual_size"]) / 1024**3) + 2
    report = {"key":image["key"],"started":dt.datetime.now(dt.timezone.utc).isoformat(),
              "tests":[], "disk_gib":disk_gib}
    report_file = directory / "acceptance.json"
    atomic_json(report_file, report)
    first = None
    for number in [0,1]:
        vmid = image["template_id"] + 80000 + number * 100000
        name = "golden-test-" + image["key"] + ("-b" if number else "-a")
        start = time.monotonic()
        clone_disk_gib = disk_gib if number==0 else math.ceil(manifest["prepared_virtual_size"] / 1024**3)
        remote(catalog, dict(action="clone",vmid=vmid,key=image["key"],
            template_id=manifest.get("candidate_template_id", image["template_id"]), storage=catalog["storage"],name=name,
            public_key=public if number==0 else None,extra_public_key=public if number else None,
            memory_mib=image["memory_mib"],disk_gib=clone_disk_gib))
        deadline = time.monotonic()+600
        while time.monotonic()<deadline:
            status = remote(catalog,dict(action="ready",key=image["key"],vmid=vmid))
            if status["ready"]:
                break
            time.sleep(5)
        else:raise TimeoutError("Guest agent/DHCP did not become ready")
        prepare_ssh(catalog,image,vmid,status["addresses"][0],private,directory)
        initialization = cloud_status(catalog,image,vmid,wait=True)
        details = json.loads(checked_exec(catalog,image,vmid,PACKAGE_REPORT))
        assert details["hostname"].split(".")[0]==name,details
        assert details["agent_state"]=="active",details
        if image["family"]=="rocky":
            expected=image.get("selinux_mode",catalog.get("rocky_selinux_mode","permissive")).capitalize()
            assert details["selinux_state"]==expected,details
        if number==0:
            assert details["root_bytes"]>manifest["prepared_virtual_size"],details
        else:
            assert details["root_bytes"]<=manifest["prepared_virtual_size"],details
            assert details["root_available_bytes"]>256*1024**2,details
            details["minimum_disk_boot"]="passed"
        assert len(details["machine_id"])==32,details
        assert details["root_uuid"],details
        assert any(len(line.split())>=2 and line.split()[1]=="/" and line.split()[0]=="UUID="+details["root_uuid"] for line in details["fstab"].splitlines() if not line.lstrip().startswith("#")),"Root fstab UUID does not match mounted filesystem"
        for line in details["fstab"].splitlines():
            fields=line.split()
            if fields and not line.lstrip().startswith("#") and fields[0].startswith(("/dev/","LABEL=","PARTLABEL=","PARTUUID=")):
                raise AssertionError("Persistent filesystem reference must use UUID: "+line)
        details.update(vmid=vmid,ip=status["addresses"][0],cloud_init=initialization,
                       boot_and_init_seconds=round(time.monotonic()-start,2))
        if number==0:
            known_hosts = directory / "test_known_hosts"
            known_hosts.write_text(details["ip"]+" "+details["ssh_host_key"]+"\n")
            ssh = ["ssh","-F","/dev/null","-i",str(private),"-o","IdentitiesOnly=yes",
                   "-o","BatchMode=yes","-o","StrictHostKeyChecking=yes",
                   "-o","UserKnownHostsFile="+str(known_hosts),"ansible@"+details["ip"]]
            result = subprocess.run(ssh+["sudo -n true"],shell=False, capture_output=True,text=True,check=True,timeout=60)
            details["injected_ssh_key_and_sudo"]="passed"
            inventory = checked_exec(catalog,image,vmid,PACKAGE_INVENTORY,timeout=180)
            (directory / "package-inventory.tsv").write_text(inventory)
            updates = checked_exec(catalog,image,vmid,UPDATE_REPORT,timeout=300)
            details["updates"]=json.loads(updates)
            if details["updates"]["pending"]:
                report.update(status="updates-pending",tests=[details])
                atomic_json(report_file,report)
                manifest["status"]="updates-pending"
                atomic_json(directory/"manifest.json",manifest)
                remote(catalog,dict(action="delete",key=image["key"],vmid=vmid))
                raise RuntimeError("Candidate has pending package upgrades; rebuild before acceptance")
            schema_command = r"""python3 - <<'PYSCHEMA'
import pathlib,subprocess,cloudinit
helptext=subprocess.run(['cloud-init','schema','--help'],text=True,shell=False, capture_output=True,check=True).stdout
if '--docs' in helptext:
    subprocess.run(['cloud-init','schema','--docs','all'],check=True)
else:
    matches=list(pathlib.Path(cloudinit.__file__).parent.rglob('schema-cloud-config-v1.json'))
    if len(matches)!=1:raise RuntimeError('Cannot locate installed cloud-config schema')
    print('Installed cloud-config JSON schema: '+str(matches[0]))
    print(matches[0].read_text())
PYSCHEMA"""
            schema = checked_exec(catalog,image,vmid,schema_command,timeout=180)
            (directory / "cloud-init-schema.txt").write_text(schema)
            before = details["root_bytes"]
            result = remote(catalog,dict(action="grow",key=image["key"],vmid=vmid))
            if result.get("status")!="disk-grown":raise RuntimeError(json.dumps(result))
            checked_exec(catalog,image,vmid,GROW_ROOT)
            after=json.loads(checked_exec(catalog,image,vmid,PACKAGE_REPORT))
            assert after["root_bytes"]>before+1024**3,(before,after["root_bytes"])
            assert after["root_uuid"]==details["root_uuid"],"Disk growth changed filesystem UUID"
            details["grown_root_bytes"]=after["root_bytes"]
            first=details
        else:
            assert details["machine_id"]!=first["machine_id"],"Duplicated machine-id"
            assert details["hardware_uuid"]!=first["hardware_uuid"],"Duplicated virtual hardware UUID"
            assert details["ssh_host_key"]!=first["ssh_host_key"],"Duplicated SSH host key"
            assert set(manifest["template"]["bootstrap_fingerprints"]) <= set(details["authorized_key_fingerprints"]), "Missing site bootstrap key"
            details["site_bootstrap_access"]="passed"
            details["unique_identity"]="passed"
        report["tests"].append(details)
        atomic_json(report_file, report)
        remote(catalog,dict(action="delete",key=image["key"],vmid=vmid))
    report.update(status="passed",completed=dt.datetime.now(dt.timezone.utc).isoformat())
    atomic_json(report_file,report)
    remote(catalog,dict(action="mark-accepted",key=image["key"],
           vmid=manifest.get("candidate_template_id",image["template_id"])))
    manifest.update(status="accepted",acceptance_completed=report["completed"])
    atomic_json(directory/"manifest.json",manifest)
    print("ACCEPTED",image["key"],"pending updates:",len(first["updates"]["pending"]),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["template","test"])
    parser.add_argument("--state",type=Path,required=True)
    parser.add_argument("--catalog",type=Path,default=ROOT/"images/catalog.json")
    parser.add_argument("--image",action="append",default=[])
    parser.add_argument("--regenerate-retired",action="store_true")
    args=parser.parse_args()
    catalog=json.loads(args.catalog.read_text())
    for image in selected(catalog,args.image,args.regenerate_retired):
        if args.action == "template":
            template(image,catalog,args.state,candidate=True)
        else:
            test(image,catalog,args.state)


if __name__=="__main__":
    main()
