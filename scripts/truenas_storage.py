#!/usr/bin/env python3
"""Plan or configure storage on a verified lab TrueNAS VM."""

import fcntl
import ipaddress
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import uuid
from contextlib import contextmanager
from pathlib import Path


GIB = 1024 ** 3


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


class Middleware:
    def __init__(self, profile):
        self.profile = profile
        self.apply = False
        self.changes = []
        node = profile["proxmox_host"]
        self.vmid = profile["vmid"]
        require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*", node), "Invalid host")
        require(type(self.vmid) is int and self.vmid >= 100, "Invalid VM ID")
        self.ssh = [
            "/usr/bin/ssh", "-F", "/dev/null", "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10", f"root@{node}",
        ]

    def remote(self, *args):
        # SSH passes one remote shell command; quote each remote argument.
        result = subprocess.run(
            self.ssh + [shlex.join(map(str, args))], shell=False,
            capture_output=True, text=True, check=False, timeout=420,
        )
        require(result.returncode == 0, f"Remote command failed: {args[0]} {args[1]}")
        return result.stdout

    def guest(self, *args):
        reply = json.loads(self.remote("qm", "guest", "exec", self.vmid, "--timeout", 390, "--", *args))
        require(reply.get("exited") and reply.get("exitcode") == 0,
                f"Appliance command failed: {args[0]} {args[-1] if len(args) == 1 else args[1]}")
        return reply.get("out-data", "").strip()

    def call(self, method, *params, job=False):
        args = ["/usr/bin/midclt", "call"]
        if job:
            args.append("-job")
        response = self.guest(*args, method, *(json.dumps(value) for value in params))
        if method == "system.version":
            return response
        if response in {"True", "False"}:
            return response == "True"
        if response in {"", "None"}:
            return None
        try:
            return json.loads(response)
        except json.JSONDecodeError as error:
            raise ValueError(f"Unexpected middleware response for {method}") from error

    def find(self, method, identity, *, sole=False):
        rows = self.call(f"{method}.query")
        matches = [row for row in rows if all(row.get(key) == value for key, value in identity.items())]
        require(len(matches) <= 1, f"Ambiguous {method} identity")
        if sole:
            require(len(rows) == len(matches), f"Unrelated {method} resources are present")
        return matches[0] if matches else None


class Appliance(Middleware):
    def __init__(self, profile):
        super().__init__(profile)
        require(600 <= self.vmid <= 700, "Invalid lab VM ID")
        self.vm_storage = profile.get("vm_storage", "iscsi")
        require(self.vm_storage in ("nfs", "iscsi"), "Invalid VM storage protocol")

    def verify(self):
        p = self.profile
        require(p["mode"] == "lab", "Storage writes require an isolated lab profile")
        expected_uuid = str(uuid.UUID(p["vm_uuid"]))
        bridge, store = p["bridge"], p["bootstrap_storage"]
        require(re.fullmatch(r"vmbr[0-9]+", bridge), "Invalid bridge")
        require(re.fullmatch(r"[a-zA-Z0-9_-]+", store), "Invalid bootstrap datastore")
        require(self.remote("hostname", "-s").strip() == p["proxmox_node"], "Wrong Proxmox node")
        config = dict(line.split(": ", 1) for line in self.remote("qm", "config", self.vmid).splitlines()
                      if ": " in line)
        expected_nic = f'virtio={p["mac"].upper()},bridge={bridge}'
        require([value for key, value in config.items() if re.fullmatch(r"net[0-9]+", key)]
                == [expected_nic], "VM must have exactly the declared lab NIC")
        require(not any(key in config or any(name.startswith(key) for name in config)
                        for key in ("args", "hostpci", "usb", "hookscript")), "Unexpected VM device override")
        mount = json.loads(self.remote(
            "findmnt", "--json", "--mountpoint", p["bootstrap_mount"],
            "--output", "SOURCE,TARGET,FSTYPE,OPTIONS",
        ))["filesystems"]
        require(len(mount) == 1 and mount[0]["source"] == p["bootstrap_source"]
                and mount[0]["fstype"] in {"nfs", "nfs4"}
                and f'addr={p["bootstrap_server"]}' in mount[0]["options"].split(","),
                "Independent bootstrap mount identity mismatch")
        host_addresses = json.loads(self.remote("ip", "-j", "-4", "address", "show", "dev", bridge))
        require(not any(link.get("addr_info") for link in host_addresses),
                "Host has an IPv4 address on the isolated bridge")
        ports = json.loads(self.remote("ip", "-j", "link", "show", "master", bridge))
        require(ports and all(re.fullmatch(r"tap(?:6[0-9]{2}|700)i[0-9]+", port["ifname"])
                              for port in ports), "Isolated bridge has an unexpected port")
        expected_disks = p["disk_serials"]
        require(set(expected_disks) == {"scsi0", "scsi1", "scsi2"}
                and len(set(expected_disks.values())) == 3, "Expected three distinct disk serials")
        attached = {key for key in config if re.fullmatch(r"(?:scsi|virtio|sata|ide)[0-9]+", key)}
        require(attached == set(expected_disks), "Unexpected attached media or data disk")
        for key, serial in expected_disks.items():
            value = config[key].split(",")
            require(value[0].startswith(f"{store}:{self.vmid}/")
                    and f"serial={serial}" in value, f"Unexpected backing for {key}")
            path = Path(self.remote("pvesm", "path", value[0]).strip())
            require(path.is_relative_to(p["bootstrap_mount"]), f"Wrong datastore mount for {key}")
        machine_uuid = self.guest("/usr/bin/cat", "/sys/class/dmi/id/product_uuid")
        require(machine_uuid.lower() == expected_uuid, "Wrong guest UUID")
        require(self.call("system.version") == p["version"], "Wrong TrueNAS version")
        for family in ("-4", "-6"):
            require(not json.loads(self.guest("/usr/sbin/ip", "-j", family, "route", "show", "default")),
                    "Lab appliance has a default route")
        network = ipaddress.ip_network(p["lab_network"])
        address = ipaddress.ip_address(p["address"])
        client_key = "vm_images_client" if self.vm_storage == "nfs" else "initiator_address"
        client = ipaddress.ip_address(p[client_key])
        homes = [ipaddress.ip_address(host) for host in p["home_clients"]]
        require(network.version == 4 and network.is_private and address in network
                and client in network and client != address and homes
                and all(host in network and host != address for host in homes), "Invalid lab address scope")
        links = json.loads(self.guest("/usr/sbin/ip", "-j", "-4", "address", "show"))
        lab_links = [link for link in links if link["ifname"] != "lo"]
        addresses = [(item["local"], item["prefixlen"]) for link in lab_links
                     for item in link.get("addr_info", [])]
        require(addresses == [(str(address), network.prefixlen)], "Wrong lab appliance address")
        require(ipaddress.ip_address(p["bootstrap_server"]) not in network,
                "Bootstrap NFS server belongs to the lab network")
        if self.vm_storage == "nfs":
            require(client not in homes, "The VM images client must be separate from home clients")
            disk_name_key, disk_size_key = "vm_images_dataset", "vm_images_quota_gib"
            names = ("pool", "home_dataset", disk_name_key)
        else:
            require(re.fullmatch(r"iqn\.[0-9]{4}-[0-9]{2}\.[a-z0-9.:-]+", p["initiator_iqn"]),
                    "Invalid initiator IQN")
            require(re.fullmatch(r"[A-Za-z0-9]{1,20}", p["extent_serial"]), "Invalid extent serial")
            disk_name_key, disk_size_key = "block_volume", "block_size_gib"
            names = ("pool", "home_dataset", disk_name_key, "target")
        for key in names:
            require(re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", p[key]), f"Invalid {key}")
        require(p["home_dataset"] != p[disk_name_key], "Overlapping home and VM storage names")
        for limit in ("home_quota_gib", disk_size_key):
            require(type(p[limit]) is int and 0 < p[limit] <= 32, f"Invalid capacity: {limit}")
        require(p["home_quota_gib"] + p[disk_size_key] <= 48, "Service capacity exceeds lab limit")
        disks = self.call("disk.query")
        names = {disk["serial"]: disk["name"] for disk in disks if disk["serial"] in expected_disks.values()}
        require(len(names) == 3 and len(set(names.values())) == 3, "Unexpected guest disk serials")
        boot = self.call("boot.get_disks")
        require(boot == [names[expected_disks["scsi0"]]], "Boot disk identity mismatch")
        return [names[expected_disks[key]] for key in ("scsi1", "scsi2")]

    def create(self, name, body, job=False):
        self.changes.append(name)
        if self.apply:
            return self.call(name, body, job=job)
        return {}

    def ensure(self, method, identity, body, verify=None, *, sole=True):
        row = self.find(method, identity, sole=sole)
        if row is None:
            self.create(f"{method}.create", body)
            if not self.apply:
                return {}
            row = self.find(method, identity, sole=sole)
            require(row is not None, f"Created {method} was not returned by its query")
        fields = body if verify is None else verify
        require(all(row.get(key) == value for key, value in fields.items()), f"Unexpected {method} settings")
        return row

    def configure(self, disks):
        p = self.profile
        pool = self.find("pool", {"name": p["pool"]})
        if pool is None:
            require(not self.call("pool.query"), "Unexpected existing pool")
            require(not self.call("pool.import_find", job=True), "Importable pool present")
        else:
            topology = pool["topology"]
            children = topology["data"]
            require(pool["status"] == "ONLINE" and len(children) == 1
                    and children[0]["type"] == "MIRROR"
                    and {row.get("disk") for row in children[0]["children"]} == set(disks)
                    and not any(devices for name, devices in topology.items() if name != "data"),
                    "Unexpected pool topology or status")

        delegated_nfs = p.get("nfs_policy_managed", False)
        require(type(delegated_nfs) is bool, "nfs_policy_managed must be boolean")
        if self.vm_storage == "iscsi":
            chap_tag = p.get("iscsi_chap_tag")
            require(type(chap_tag) is int and chap_tag > 0, "Declare a dedicated iSCSI CHAP tag")
            require(self.find("iscsi.auth", {"tag": chap_tag}) is not None,
                    "Create the declared iSCSI CHAP credential before configuring storage")
        if pool is None:
            self.create("pool.create", {"name": p["pool"], "topology": {
                "data": [{"type": "MIRROR", "disks": disks}],
            }}, job=True)

        homes = f'{p["pool"]}/{p["home_dataset"]}'
        self.ensure_filesystem(homes, p["home_quota_gib"])
        if self.vm_storage == "nfs":
            images = f'{p["pool"]}/{p["vm_images_dataset"]}'
            self.ensure_filesystem(images, p["vm_images_quota_gib"])
            if not delegated_nfs:
                self.configure_nfs(homes, images)
            return

        block = f'{p["pool"]}/{p["block_volume"]}'
        size = p["block_size_gib"] * GIB
        row = self.find("pool.dataset", {"id": block})
        if row is None:
            self.create("pool.dataset.create", {
                "name": block, "type": "VOLUME", "volsize": size, "sparse": False,
            })
        else:
            require(row["type"] == "VOLUME" and int(row["volsize"]["rawvalue"]) == size,
                    f"Unexpected dataset type or capacity: {block}")
            require(int(row["refreservation"]["rawvalue"]) >= size,
                    "Existing block volume does not reserve its full capacity")

        if not delegated_nfs:
            self.ensure_export(homes, p["home_clients"])
        label = f'Lab {p["target"]}'
        portal_settings = {
            "comment": label, "listen": [{"ip": p["address"]}], "discovery_authmethod": "NONE",
        }
        portal = self.ensure("iscsi.portal", {"comment": label}, portal_settings, {
            **portal_settings, "listen": [{"ip": p["address"], "port": 3260}],
        })
        initiator = self.ensure("iscsi.initiator", {"comment": label}, {
            "comment": label, "initiators": [p["initiator_iqn"]],
        })
        target = self.ensure("iscsi.target", {"name": p["target"]}, {
            "name": p["target"], "mode": "ISCSI", "auth_networks": [f'{p["initiator_address"]}/32'],
            "groups": [{"portal": portal.get("id"), "initiator": initiator.get("id"),
                        "authmethod": "CHAP", "auth": chap_tag}],
        })
        extent = self.ensure("iscsi.extent", {"name": p["target"]}, {
            "name": p["target"], "type": "DISK", "disk": f"zvol/{block}",
            "serial": p["extent_serial"], "insecure_tpc": False, "enabled": True, "ro": False,
        })
        if target and extent:
            self.ensure("iscsi.targetextent", {"target": target["id"], "lunid": 0}, {
                "target": target["id"], "extent": extent["id"], "lunid": 0,
            })
        else:
            self.changes.append("iscsi.targetextent.create")
        services = ("iscsitarget",) if delegated_nfs else ("nfs", "iscsitarget")
        for service_name in services:
            self.enable_service(service_name)

    def ensure_filesystem(self, name, quota_gib):
        quota = quota_gib * GIB
        row = self.find("pool.dataset", {"id": name})
        if row is None:
            self.create("pool.dataset.create", {
                "name": name, "type": "FILESYSTEM", "quota": quota,
                "acltype": "POSIX", "aclmode": "DISCARD",
            })
            return
        require(row["type"] == "FILESYSTEM" and int(row["quota"]["rawvalue"]) == quota,
                f"Unexpected dataset type or capacity: {name}")
        require(row["acltype"]["value"].upper() == "POSIX", "Unexpected filesystem ACL type")
        require(row["aclmode"]["value"].upper() == "DISCARD", "Unexpected filesystem ACL mode")

    def configure_nfs(self, homes, images):
        paths = {f"/mnt/{homes}", f"/mnt/{images}"}
        exports = self.call("sharing.nfs.query")
        require(all(row.get("path") in paths for row in exports),
                "Unrelated sharing.nfs resources are present")
        self.ensure_export(homes, self.profile["home_clients"], sole=False)
        self.ensure_export(images, [self.profile["vm_images_client"]], root_mapping=True, sole=False)
        protocols = self.call("nfs.config")["protocols"]
        if "NFSV4" not in protocols:
            self.changes.append("nfs enable NFSv4")
            if self.apply:
                self.call("nfs.update", {"protocols": [*protocols, "NFSV4"]})
        self.enable_service("nfs")

    def ensure_export(self, dataset, clients, *, root_mapping=False, sole=True):
        export = {
            "path": f"/mnt/{dataset}", "hosts": clients, "networks": [],
            "security": ["SYS"], "ro": False, "enabled": True,
        }
        mappings = dict.fromkeys(("maproot_user", "maproot_group", "mapall_user", "mapall_group"))
        if root_mapping:
            # Proxmox creates VM image files as root on its dedicated export.
            export.update(maproot_user="root", maproot_group="root")
            mappings.update(maproot_user="root", maproot_group="root")
        expected = {**export, **mappings}
        if not sole:
            expected["aliases"] = []
        self.ensure("sharing.nfs", {"path": export["path"]}, export, expected, sole=sole)

    def enable_service(self, service_name):
        service = self.find("service", {"service": service_name})
        require(service is not None, f"Missing service: {service_name}")
        if not service["enable"]:
            self.changes.append(f"{service_name} boot enable")
            if self.apply:
                self.call("service.update", service["id"], {"enable": True})
        if service["state"] != "RUNNING":
            self.changes.append(f"{service_name} start")
            if self.apply:
                require(self.call("service.start", service_name) is True, f"Could not start {service_name}")


@contextmanager
def appliance_lock(appliance):
    lock_path = Path(tempfile.gettempdir()) / f"truenas-storage-{os.getuid()}"
    lock_path.mkdir(mode=0o700, exist_ok=True)
    lock_stat = lock_path.lstat()
    require(not lock_path.is_symlink() and lock_stat.st_uid == os.getuid()
            and lock_stat.st_mode & 0o077 == 0, "Unsafe controller lock directory")
    target = appliance.profile["proxmox_host"]
    with (lock_path / f"{target}-{appliance.vmid}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def main():
    request = json.load(sys.stdin)
    appliance = Appliance(request["profile"])
    require(type(request["apply"]) is bool, "Apply flag must be boolean")
    with appliance_lock(appliance):
        appliance.configure(appliance.verify())
        if request["apply"] and appliance.changes:
            appliance.changes.clear()
            appliance.apply = True
            appliance.configure(appliance.verify())
    print(json.dumps({"applied": request["apply"], "changes": appliance.changes}))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as error:
        sys.exit(f"TrueNAS configuration refused: {error}")
