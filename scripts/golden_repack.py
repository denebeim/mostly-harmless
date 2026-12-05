#!/usr/bin/env python3
"""Copy a sealed UEFI cloud image into a smaller native-filesystem layout."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

MIB = 1024**2


class Guestfish:
    def __init__(self, path, readonly=False):
        command = ["guestfish", "--listen"]
        if readonly:
            command.append("--ro")
        result = subprocess.run(command+["-a", str(path)], check=True, text=True, shell=False, stdout=subprocess.PIPE)
        self.pid = int(re.search(r"GUESTFISH_PID=(\d+)", result.stdout)[1])
        try:
            self.call("run")
        except Exception:
            subprocess.run(["guestfish","--remote="+str(self.pid),"exit"],check=False)
            raise

    def call(self, *args):
        result = subprocess.run(["guestfish", "--remote="+str(self.pid), *map(str,args)],
                                check=False, text=True, shell=False, capture_output=True)
        if result.returncode:
            raise RuntimeError("guestfish "+str(args[0])+": "+result.stderr.strip())
        return result.stdout.strip()

    def close(self):
        self.call("exit")


def describe(g):
    roots = g.call("inspect-os").splitlines()
    if len(roots) != 1:
        raise ValueError("Expected one operating system")
    points = {}
    for line in g.call("inspect-get-mountpoints", roots[0]).splitlines():
        left,right = line.split(": ",1)
        point,device = (right,left) if left.startswith("/dev/") else (left,right)
        points[point] = device
    if set(points) - {"/", "/boot", "/boot/efi"} or not {"/", "/boot/efi"} <= set(points):
        raise ValueError("Unexpected mount layout: "+str(points))
    partitions = {}
    for block in g.call("part-list", "/dev/sda").split("}"):
        fields = dict(re.findall(r"(part_\w+): (\d+)",block))
        if fields:
            partitions[int(fields["part_num"])] = int(fields["part_size"])
    filesystems = []
    for point in ["/", "/boot/efi", "/boot"]:
        if point not in points:
            continue
        device = points[point]
        number = int(re.fullmatch(r"/dev/sda(\d+)",device)[1])
        filesystems.append(dict(
            point=point,device=device,number=number,bytes=partitions[number],
            fstype=g.call("vfs-type",device),uuid=g.call("vfs-uuid",device),
            label=g.call("vfs-label",device),guid=g.call("part-get-gpt-guid","/dev/sda",number),
            type_guid=g.call("part-get-gpt-type","/dev/sda",number)))
    if filesystems[0]["fstype"] not in ["ext4","xfs"] or filesystems[1]["fstype"] != "vfat":
        raise ValueError("Unsupported native filesystems")
    return filesystems,g.call("part-get-disk-guid","/dev/sda")



def partition_layout(filesystems, size):
    """Retain EFI/boot capacity and leave root physically last for growth."""
    efi = filesystems[1]
    efi_sectors = ((efi["bytes"]+MIB-1)//MIB)*2048
    efi_start,efi_end = 2048,2048+efi_sectors-1
    boot = next((f for f in filesystems if f["point"]=="/boot"),None)
    boot_sectors = ((boot["bytes"]+MIB-1)//MIB)*2048 if boot else 0
    root_start = efi_end+1+boot_sectors
    layout = {"/":(root_start,size//512-34), "/boot/efi":(efi_start,efi_end)}
    if boot:
        layout["/boot"] = (efi_end+1, efi_end+boot_sectors)
    if (size//512-34-root_start+1)*512 < 300*MIB:
        raise ValueError("Requested disk is too small with separate /boot; increase target_disk_gib")
    return layout


def repack(source, target, size_gib, report_path):
    if source.resolve() == target.resolve() or target.exists():
        raise ValueError("Repack requires a separate new target")
    size = size_gib*1024**3
    subprocess.run(["qemu-img","create","-f","qcow2",str(target),str(size)],check=True)
    original = destination = None
    with tempfile.TemporaryDirectory(prefix="repack-",dir=target.parent) as scratch:
        try:
            original = Guestfish(source,readonly=True)
            filesystems,disk_guid = describe(original)
            print("REPACK native filesystems",[(f["point"],f["fstype"],f["uuid"]) for f in filesystems],flush=True)
            destination = Guestfish(target)
            destination.call("part-init","/dev/sda","gpt")
            destination.call("part-set-disk-guid","/dev/sda",disk_guid)
            efi = filesystems[1]
            layout = partition_layout(filesystems, size)
            for number,fs in enumerate(filesystems,1):
                start,end = layout[fs["point"]]
                destination.call("part-add","/dev/sda","p",start,end)
                destination.call("part-set-gpt-guid","/dev/sda",number,fs["guid"])
                destination.call("part-set-gpt-type","/dev/sda",number,fs["type_guid"])
                fs["target_device"]="/dev/sda"+str(number)
                fs["target_bytes"]=(end-start+1)*512
            for fs in filesystems:
                device = fs["target_device"]
                print("REPACK",fs["point"],fs["target_bytes"],"bytes",flush=True)
                archive = Path(scratch)/(str(fs["number"])+(".raw" if fs["fstype"]=="vfat" else ".tar"))
                if fs["fstype"] == "vfat":
                    original.call("download",fs["device"],archive)
                    if archive.stat().st_size != fs["bytes"]:
                        raise ValueError("Incomplete EFI device copy")
                    destination.call("upload",archive,device)
                else:
                    original.call("mount-ro",fs["device"],"/")
                    original.call("tar-out","/",archive,"numericowner:true","xattrs:true","selinux:true","acls:true")
                    original.call("umount-all")
                    if fs["fstype"] == "xfs":
                        command=["mkfs.xfs","-f","-m","uuid="+fs["uuid"]+",crc=1,finobt=1,reflink=1,bigtime=1,inobtcount=1,rmapbt=0","-i","nrext64=0"]
                    elif fs["fstype"] == "ext4":
                        command=["mkfs.ext4","-F","-U",fs["uuid"],"-m","1"]
                    else:
                        raise ValueError("Unsupported boot filesystem")
                    if command is not None:
                        if fs["label"]:
                            command += ["-L",fs["label"]]
                        destination.call("debug","sh",shlex.join(command+[device]))
                    destination.call("mount",device,"/")
                    location = "/"
                    destination.call("mkdir-p",location)
                    destination.call("tar-in",archive,location,"xattrs:true","selinux:true","acls:true")
                    destination.call("sync")
                    stat = dict(re.findall(r"(\w+): (\d+)",destination.call("statvfs","/")))
                    free = int(stat["bavail"])*int(stat["frsize"])
                    if free < 128*MIB:
                        raise ValueError("Insufficient filesystem headroom after repack: "+fs["point"])
                    fs["available_bytes"] = free
                    destination.call("umount-all")
                archive.unlink()
                if destination.call("vfs-uuid",device) != fs["uuid"]:
                    raise ValueError("Filesystem UUID changed during repack")
            destination.call("sync")
            report_path.write_text(json.dumps(dict(size_bytes=size,filesystems=filesystems,disk_guid=disk_guid),indent=2)+"\n")
        finally:
            try:
                if destination:
                    destination.close()
            finally:
                if original:
                    original.close()
    subprocess.run(["qemu-img","check",str(target)],check=True)
    print("REPACKED",size_gib,"GiB",flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--target",type=Path,required=True)
    parser.add_argument("--size-gib",type=int,required=True)
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    repack(args.source,args.target,args.size_gib,args.report)
