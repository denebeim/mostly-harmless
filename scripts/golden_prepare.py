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
import shutil
import ipaddress

from golden_images import ROOT, atomic_json, digest, run, selected

DEFAULTS = """#cloud-config
# Packages are updated at image-build time, not unconditionally at clone boot.
package_update: false
package_upgrade: false
preserve_hostname: false
ssh_deletekeys: true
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
        cleanup.write_text("set -eu\n" + UUID_FSTAB + CLEANUP)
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
        minimum = image.get("minimum_disk_gib", 0) * 1024**3
        run("qemu-img", "convert", "-O", "qcow2", upstream, work)
        if minimum > manifest["upstream_virtual_size"]:
            run("qemu-img", "resize", work, str(image["minimum_disk_gib"]) + "G")
            root = run("guestfish", "--ro", "-a", work, "run", ":", "inspect-os", env=environment, capture=True).stdout.strip()
            if len(root.splitlines()) != 1:
                raise ValueError("Expected exactly one inspected operating system")
            root_uuid = run("guestfish", "--ro", "-a", work, "run", ":", "vfs-uuid", root, env=environment, capture=True).stdout.strip()
            resolved = run("guestfish", "--ro", "-a", work, "run", ":", "findfs-uuid", root_uuid, env=environment, capture=True).stdout.strip()
            match = __import__("re").fullmatch(r"(/dev/[a-z]+)([0-9]+)", resolved)
            if not match:
                raise ValueError("Unsupported root partition layout")
            commands = ("run\npart-expand-gpt " + match[1] + "\npart-resize " + match[1]
                        + " " + match[2] + " -34\nresize2fs " + resolved + "\n")
            run("guestfish", "--format=qcow2", "-a", work, input=commands, env=environment)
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
