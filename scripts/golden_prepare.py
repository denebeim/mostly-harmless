#!/usr/bin/env python3
"""Offline package installation and cleanup for verified cloud images."""
import argparse
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import subprocess
import time
import socket
import sys
import shutil
import ipaddress

from golden_images import ROOT, atomic_json, digest, run, selected

DEFAULTS = """#cloud-config
# Packages are updated at image-build time, not unconditionally at clone boot.
package_update: false
package_upgrade: false
preserve_hostname: false
ssh_deletekeys: true
ssh:
  emit_keys_to_console: true
ssh_key_console_blacklist: []
ssh_fp_console_blacklist: []
growpart:
  mode: auto
  devices: ['/']
  ignore_growroot_disabled: false
resize_rootfs: true
"""

UUID_FSTAB = r"""python3 - <<'UUIDPY'
import pathlib,subprocess
p=pathlib.Path('/etc/fstab')
lines=[]
for line in p.read_text().splitlines():
    fields=line.split()
    if fields and not line.lstrip().startswith('#') and fields[0].startswith(('LABEL=','PARTLABEL=','PARTUUID=','/dev/','UUID=')):
        spec=fields[0]
        device=subprocess.run(['findfs',spec],check=True,text=True,capture_output=True).stdout.strip() if not spec.startswith('/dev/') else spec
        uuid=subprocess.run(['blkid','-s','UUID','-o','value',device],check=True,text=True,capture_output=True).stdout.strip()
        if not uuid:raise RuntimeError('Filesystem has no UUID: '+spec)
        fields[0]='UUID='+uuid
        line='\t'.join(fields)
    lines.append(line)
p.write_text('\n'.join(lines)+'\n')
UUIDPY
"""

MINIMAL_KERNELS = r"""if command -v rpm >/dev/null 2>&1; then
python3 - <<'KERNELPY'
import functools,pathlib,subprocess,rpm
query=subprocess.run(['rpm','-qa','--qf','%{NAME} %{EPOCHNUM} %{VERSION} %{RELEASE} %{ARCH}\n'],check=True,text=True,capture_output=True)
packages=[line.split() for line in query.stdout.splitlines()]
cores=[p for p in packages if p[0]=='kernel-core']
if not cores:raise RuntimeError('No installed kernel-core')
cores.sort(key=functools.cmp_to_key(lambda a,b:rpm.labelCompare(tuple(a[1:4]),tuple(b[1:4]))))
latest=cores[-1]
old={(p[2],p[3],p[4]) for p in cores[:-1]}
names={'kernel','kernel-core','kernel-modules','kernel-modules-core','kernel-modules-extra'}
remove=[p[0]+'-'+p[2]+'-'+p[3]+'.'+p[4] for p in packages if p[0] in names and tuple(p[2:5]) in old]
if remove:subprocess.run(['dnf','-y','--disablerepo=*','remove',*remove],check=True)
pathlib.Path('/etc/dracut.conf.d/90-deepthot-no-rescue.conf').write_text('dracut_rescue_image="no"\n')
for pattern in ['vmlinuz-0-rescue-*','.vmlinuz-0-rescue-*.hmac','initramfs-0-rescue-*','loader/entries/*-0-rescue.conf']:
 for path in pathlib.Path('/boot').glob(pattern):path.unlink()
for path in pathlib.Path('/boot/loader/entries').glob('*.conf'):
 lines=[line.split() for line in path.read_text().splitlines()]
 entry=next((fields[1] for fields in lines if len(fields)>1 and fields[0]=='linux'),None)
 if entry and entry.startswith('/') and not pathlib.Path('/boot'+entry).exists() and not pathlib.Path(entry).exists():path.unlink()
version=latest[2]+'-'+latest[3]+'.'+latest[4]
kernel=pathlib.Path('/boot/vmlinuz-'+version)
if not kernel.exists():raise RuntimeError('Retained kernel is missing')
subprocess.run(['grubby','--set-default',str(kernel)],check=True)
print('Retained latest kernel',version)
KERNELPY
fi
"""

FINALIZE_BOOT = r"""set -eu
python3 - <<'BLSPY'
import pathlib,re,subprocess
entries=[line.split() for line in pathlib.Path('/etc/fstab').read_text().splitlines() if line.strip() and not line.lstrip().startswith('#')]
root=next(fields[0] for fields in entries if fields[1]=='/')
if not root.startswith('UUID='):raise RuntimeError('Root must use a filesystem UUID')
separate_boot=any(fields[1]=='/boot' for fields in entries)
extra=''
selinux=pathlib.Path('/etc/selinux/config')
if selinux.exists():
 mode='@SELINUX_MODE@'
 if mode not in ['enforcing','permissive','disabled']:raise RuntimeError('Invalid SELinux mode')
 selinux.write_text(re.sub(r'^SELINUX=.*$','SELINUX='+mode,selinux.read_text(),flags=re.M))
 extra={'enforcing':' enforcing=1','permissive':' enforcing=0','disabled':' selinux=0'}[mode]
options='root='+root+' ro console=tty0 console=ttyS0,115200n8'+extra
pathlib.Path('/etc/kernel').mkdir(exist_ok=True)
pathlib.Path('/etc/kernel/cmdline').write_text(options+'\n')
for path in pathlib.Path('/boot/loader/entries').glob('*.conf'):
 lines=[]
 for line in path.read_text().splitlines():
  fields=line.split()
  if fields and fields[0] in ['linux','initrd']:
   for i in range(1,len(fields)):
    token=fields[i]
    if separate_boot and token.startswith('/boot/'):fields[i]=token[len('/boot'):]
    elif not separate_boot and token.startswith('/') and not token.startswith('/boot/') and pathlib.Path('/boot'+token).exists():fields[i]='/boot'+token
   line=' '.join(fields)
  if fields and fields[0]=='options':line='options '+options
  lines.append(line)
 path.write_text('\n'.join(lines)+'\n')
grub=pathlib.Path('/etc/default/grub')
text=grub.read_text() if grub.exists() else ''
settings={'GRUB_CMDLINE_LINUX':'console=tty0 console=ttyS0,115200n8'+extra,'GRUB_CMDLINE_LINUX_DEFAULT':'','GRUB_FORCE_PARTUUID':'','GRUB_DISABLE_LINUX_PARTUUID':'true','GRUB_DISABLE_LINUX_UUID':'false'}
for key,value in settings.items():
 line=key+'="'+value+'"'
 if re.search('^'+key+'=',text,re.M):text=re.sub('^'+key+'=.*$',line,text,flags=re.M)
 else:text+='\n'+line+'\n'
grub.write_text(text)
force=pathlib.Path('/etc/default/grub.d/40-force-partuuid.cfg')
if force.exists():force.write_text('GRUB_FORCE_PARTUUID=""\n')
if pathlib.Path('/boot/grub2/grubenv').exists():
 subprocess.run(['grub2-editenv','/boot/grub2/grubenv','set','kernelopts='+options],check=True)
BLSPY
if command -v update-grub >/dev/null 2>&1; then
 update-grub
elif command -v grub2-mkconfig >/dev/null 2>&1; then
 kernel=$(rpm -q kernel-core --qf '%{VERSION}-%{RELEASE}.%{ARCH}\n' | sort -V | tail -1)
 dracut --force --no-hostonly --no-hostonly-cmdline "/boot/initramfs-$kernel.img" "$kernel"
 grub2-mkconfig -o /boot/grub2/grub.cfg
 grubby --set-default "/boot/vmlinuz-$kernel"
else
 echo 'No supported boot configuration generator' >&2
 exit 1
fi
"""


CLEANUP = """set -eu
systemctl enable qemu-guest-agent.service
if command -v apt-get >/dev/null 2>&1; then
    apt-get -y autoremove --purge
    apt-get clean
    rm -rf /var/lib/apt/lists/*
else
    dnf clean all
fi
cloud-init clean --logs --machine-id --seed
# Offline cloud-init may not detect systemd. All catalogue guests use it.
rm -f /etc/machine-id
printf 'uninitialized\n' > /etc/machine-id
rm -f /etc/ssh/ssh_host_* /root/.bash_history /var/lib/systemd/random-seed
if [ -d /var/lib/dbus ]; then
    rm -f /var/lib/dbus/machine-id
    ln -s /etc/machine-id /var/lib/dbus/machine-id
fi
rm -f /var/lib/dhcp/*.leases /var/lib/NetworkManager/*lease*
find /var/log -type f -exec truncate -s 0 {} +
rm -rf /tmp/* /var/tmp/*
sync
"""


def prepare(image, catalog, state):
    directory = state / image["key"]
    if shutil.disk_usage(state).free < 8 * 1024**3:
        raise RuntimeError("Image worker has less than 8 GiB free; refusing build")
    manifest_file = directory / "manifest.json"
    manifest = json.loads(manifest_file.read_text())
    manifest.pop("candidate_template_id", None)
    manifest.pop("template", None)
    manifest.pop("published_template", None)
    upstream = directory / "upstream.qcow2"
    if digest(upstream, manifest["checksum_algorithm"]) != manifest["checksum"]:
        raise ValueError("Verified source has changed")
    with (directory / "prepare.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        work = directory / "customizing.qcow2"
        final = directory / "prepared.qcow2"
        config = directory / "90-deepthot.cfg"
        cleanup = directory / "cleanup.sh"
        config.write_text(DEFAULTS)
        cleanup.write_text("set -eu\n" + UUID_FSTAB + MINIMAL_KERNELS + CLEANUP)
        start = time.monotonic()
        manifest.update(status="customizing", build_started=dt.datetime.now(dt.timezone.utc).isoformat())
        atomic_json(manifest_file, manifest)
        environment = dict(os.environ, LIBGUESTFS_BACKEND="direct")
        environment["PATH"] = str(ROOT / "scripts/image-worker-bin") + os.pathsep + environment["PATH"]
        if os.environ.get("GOLDEN_APPLIANCE_KERNEL"):
            kernel = Path(os.environ["GOLDEN_APPLIANCE_KERNEL"])
            environment["SUPERMIN_KERNEL"] = str(kernel)
            environment["SUPERMIN_MODULES"] = "/lib/modules/" + (kernel.parent / "version").read_text().strip()
        elif (state / "worker-kernel").exists():
            environment["SUPERMIN_KERNEL"] = str(state / "worker-kernel")
            version_file = state / "worker-kernel.version"
            version = version_file.read_text().strip() if version_file.exists() else os.uname().release
            environment["SUPERMIN_MODULES"] = "/lib/modules/" + version
        run("qemu-img", "convert", "-O", "qcow2", upstream, work)
        packages = catalog["packages"] + image.get("extra_packages", [])
        if any(not __import__("re").fullmatch(r"[a-z0-9+.-]+", p) for p in packages):
            raise ValueError("Invalid package name")
        install = directory / "install.sh"
        build_dns = str(ipaddress.ip_address(catalog["dns"]))
        install.write_text(
            "set -eu\n"
            "if [ -e /etc/resolv.conf ] || [ -L /etc/resolv.conf ]; then cp -a /etc/resolv.conf /etc/resolv.conf.deepthot-original; fi\n"
            "rm -f /etc/resolv.conf\n"
            "printf 'nameserver " + build_dns + "\\n' > /etc/resolv.conf\n"
            "if command -v apt-get >/dev/null 2>&1; then\n"
            "  export DEBIAN_FRONTEND=noninteractive\n"
            "  apt-get -o Acquire::ForceIPv4=true -o Acquire::Retries=1 -o Acquire::http::Timeout=30 -o APT::Update::Error-Mode=any update\n"
            "  apt-get -y -o Acquire::ForceIPv4=true -o Dpkg::Options::=--force-confnew dist-upgrade\n"
            "  apt-get -y -o Acquire::ForceIPv4=true --no-install-recommends install " + " ".join(packages) + "\n"
            "else\n"
            "  dnf -y --setopt=ip_resolve=4 --refresh upgrade\n"
            "  dnf -y --setopt=ip_resolve=4 --setopt=install_weak_deps=False install " + " ".join(packages) + "\n"
            "fi\n"
            "rm -f /etc/resolv.conf\n"
            "if [ -e /etc/resolv.conf.deepthot-original ] || [ -L /etc/resolv.conf.deepthot-original ]; then mv /etc/resolv.conf.deepthot-original /etc/resolv.conf; fi\n"
        )
        command = ["virt-customize", "--format", "qcow2", "-a", str(work),
                   "--memsize", "1536", "--smp", "2", "--network",
                   "--run", str(install),
                   "--copy-in", str(config) + ":/etc/cloud/cloud.cfg.d",
                   "--run", str(cleanup), "--no-logfile"]
        if image["family"] == "rocky":
            command.append("--selinux-relabel")
        try:
            run(*command, env=environment)
        except Exception as error:
            manifest.update(status="prepare-failed", error=str(error),
                            failed_at=dt.datetime.now(dt.timezone.utc).isoformat())
            atomic_json(manifest_file, manifest)
            raise
        repacked = directory / "repacked.qcow2"
        repacked.unlink(missing_ok=True)
        report = directory / "repack.json"
        manifest["status"] = "right-sizing"
        atomic_json(manifest_file,manifest)
        run(sys.executable,ROOT / "scripts/golden_repack.py", "--source",work,
            "--target",repacked,"--size-gib",image.get("target_disk_gib",catalog["default_disk_gib"]),
            "--report",report,env=environment)
        finalize = directory / "finalize-boot.sh"
        selinux_mode=image.get("selinux_mode",catalog.get("rocky_selinux_mode","permissive"))
        if selinux_mode not in ["enforcing","permissive","disabled"]:
            raise ValueError("Invalid SELinux build mode")
        finalize.write_text(FINALIZE_BOOT.replace("@SELINUX_MODE@",selinux_mode)+CLEANUP)
        finish = ["virt-customize","--format","qcow2","-a",repacked,"--memsize","1536",
                  "--smp","2","--run",finalize,"--no-logfile"]
        if image["family"] == "rocky":
            finish.append("--selinux-relabel")
        run(*finish,env=environment)
        work.unlink()
        os.replace(repacked,work)
        manifest["repack"] = json.loads(report.read_text())
        run("virt-sparsify", "--in-place", "--format", "qcow2", work, env=environment)
        run("qemu-img", "check", work)
        compressed = directory / "prepared.next.qcow2"
        run("qemu-img", "convert", "-c", "-O", "qcow2", work, compressed)
        run("qemu-img", "check", compressed)
        os.replace(compressed, final)
        work.unlink()
        manifest.update(
            status="prepared", build_host=socket.gethostname(), built_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            build_seconds=round(time.monotonic()-start, 2),
            prepared_sha256=digest(final), prepared_bytes=final.stat().st_size,
            prepared_virtual_size=json.loads(run("qemu-img","info","--output=json",final,capture=True).stdout)["virtual-size"],
            packages=catalog["packages"] + image.get("extra_packages", []),
        )
        atomic_json(manifest_file, manifest)
        print("PREPARED", image["key"], manifest["build_seconds"], "seconds", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=ROOT / "images/catalog.json")
    parser.add_argument("--image", action="append", default=[])
    parser.add_argument("--regenerate-retired", action="store_true")
    args = parser.parse_args()
    catalog = json.loads(args.catalog.read_text())
    for image in selected(catalog, args.image, args.regenerate_retired):
        prepare(image, catalog, args.state)


if __name__ == "__main__":
    main()
