#!/usr/bin/env python3
"""Discover released Ubuntu LTS, Rocky majors and Debian stable without dropping history."""
import copy
import json
from pathlib import Path
import re
import subprocess


def text(url):
    return subprocess.run(["curl","--proto","=https","--proto-redir","=https","-4","--fail","--location","--silent","--show-error",
                           "--connect-timeout","15","--max-time","60",url],
                          check=True,capture_output=True,text=True).stdout


def ubuntu_releases(data):
    releases=[]
    for paragraph in re.split(r"\n\s*\n",data.strip()):
        fields=dict(line.split(": ",1) for line in paragraph.splitlines() if ": " in line)
        match=re.match(r"(\d{2})\.04(?:\.\d+)?\s+LTS",fields.get("Version",""))
        if match and fields.get("Supported")=="1":
            releases.append((int(match[1]),fields["Dist"]))
    result=sorted(set(releases),reverse=True)[:2]
    if len(result)!=2:
        raise ValueError("Could not establish current and previous released Ubuntu LTS")
    return result


def rocky_releases(data):
    values=sorted({int(n) for n in re.findall(r'href="(\d{1,2})/"',data)},reverse=True)
    if len(values)<2:
        raise ValueError("Could not establish two Rocky release directories")
    return values[:2]


def debian_release(data):
    fields=dict(line.split(": ",1) for line in data.splitlines() if ": " in line)
    if fields.get("Origin")!="Debian" or fields.get("Suite")!="stable":
        raise ValueError("Debian metadata is not stable")
    major=int(fields["Version"].split(".")[0])
    codename=fields["Codename"]
    if not re.fullmatch(r"[a-z]+",codename) or not 1<=major<=99:
        raise ValueError("Invalid Debian release")
    return major,codename


def discover(catalog):
    result=copy.deepcopy(catalog)
    known={x["key"]:x for x in result["images"]}
    desired=[]
    for year,codename in ubuntu_releases(text("https://changelogs.ubuntu.com/meta-release-lts")):
        key="ubuntu-"+str(year)+"-04"
        desired.append(dict(key=key,family="ubuntu",release=str(year)+".04",
            template_id=None,active=True,memory_mib=512,
            extra_packages=["cloud-guest-utils"],
            url=f"https://cloud-images.ubuntu.com/minimal/releases/{codename}/release/ubuntu-{year}.04-minimal-cloudimg-amd64.img",
            checksum="SHA256SUMS",signature="SHA256SUMS.gpg",
            keyring="/usr/share/keyrings/ubuntu-cloudimage-keyring.gpg"))
    for major in rocky_releases(text("https://dl.rockylinux.org/pub/rocky/")):
        key="rocky-"+str(major)
        desired.append(dict(key=key,family="rocky",release=str(major),template_id=None,
            active=True,memory_mib=1024,extra_packages=["cloud-utils-growpart"],
            url=f"https://dl.rockylinux.org/pub/rocky/{major}/images/x86_64/Rocky-{major}-GenericCloud-Base.latest.x86_64.qcow2",
            checksum=f"Rocky-{major}-GenericCloud-Base.latest.x86_64.qcow2.CHECKSUM",
            signature=f"Rocky-{major}-GenericCloud-Base.latest.x86_64.qcow2.CHECKSUM.asc",
            public_key=f"https://dl.rockylinux.org/pub/rocky/RPM-GPG-KEY-Rocky-{major}"))
    major,codename=debian_release(text("https://deb.debian.org/debian/dists/stable/Release"))
    desired.append(dict(key="debian-"+str(major),family="debian",release=str(major),
        template_id=None,active=True,memory_mib=512,extra_packages=["cloud-guest-utils"],
        url=f"https://cloud.debian.org/images/cloud/{codename}/latest/debian-{major}-genericcloud-amd64.qcow2",
        checksum="SHA512SUMS",keyring="debian-cloud"))
    target={x["key"] for x in desired}
    for entry in known.values():
        entry["active"]=entry["key"] in target
    for entry in desired:
        if entry["key"] in known:
            existing=known[entry["key"]]
            entry["template_id"]=existing["template_id"]
            entry={**existing,**entry}
        if entry["template_id"] is None:
            base={"ubuntu":1000,"rocky":1100,"debian":1200}[entry["family"]]
            used={x["template_id"] for x in known.values()}
            entry["template_id"]=next((n for n in range(base,base+100) if n not in used),None)
            if entry["template_id"] is None:raise ValueError("Distribution template range exhausted")
        known[entry["key"]]=entry
    result["images"]=list(known.values())
    return result
