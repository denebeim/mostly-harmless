"""Staged TrueNAS SCALE installation on independent Proxmox storage."""
import ipaddress
import json
import re
import subprocess
import sys
import uuid
from pathlib import PurePosixPath

from truenas_storage import Appliance, Middleware, appliance_lock, require


VERSION = "TrueNAS-SCALE-24.10.2.4"
ISO = VERSION + ".iso"
URL = "https://download.truenas.com/TrueNAS-SCALE-ElectricEel/24.10.2.4/" + ISO
SHA256 = "9aa926f3fe72e012bd01d6870e9c2e4475a43be0d38ad61b31a607ce29c38a31"


class Builder(Middleware):
    def change(self, label, *args):
        self.changes.append(label)
        if self.apply:
            self.remote(*args)

    def config(self):
        lines = self.remote("qm", "config", self.vmid).splitlines()
        return dict(line.split(": ", 1) for line in lines if ": " in line)

    def identity(self, config):
        p = self.profile
        require(self.remote("hostname", "-s").strip() == p["proxmox_node"], "Wrong node")
        expected = "uuid=" + str(uuid.UUID(p["vm_uuid"]))
        require(expected in config["smbios1"].split(","), "Wrong VM UUID")
        require(config["name"] == p["name"], "Wrong VM name")

    def inspect(self):
        """No write methods, including on a production recovery target."""
        p = self.profile
        self.identity(self.config())
        require(self.guest("cat", "/sys/class/dmi/id/product_uuid").lower()
                == str(uuid.UUID(p["vm_uuid"])), "Wrong guest UUID")
        require(self.call("system.version") == p["version"], "Wrong version")
        pools = self.call("pool.query")
        require(any(str(pool["guid"]) == str(p["pool_guid"]) and pool["name"] == p["pool"]
                    and pool["status"] == "ONLINE" for pool in pools), "Expected pool is not online")
        addresses = {a["address"] for nic in self.call("interface.query") for a in nic["aliases"]}
        require(p["address"] in addresses, "Expected address missing")
        exports = {row["path"] for row in self.call("sharing.nfs.query") if row["enabled"]}
        require(p["expected_exports"] and set(p["expected_exports"]) <= exports, "Missing exports")
        require(any(s["service"] == "nfs" and s["state"] == "RUNNING"
                    for s in self.call("service.query")), "NFS is stopped")

    def preflight(self):
        p = self.profile
        require(p["mode"] == "lab" and 600 <= self.vmid <= 700, "Lab targets only")
        require(p["version"] == VERSION, "Unsupported installer version")
        require(re.fullmatch(r"[a-z0-9][a-z0-9.-]*", p["name"]), "Invalid VM name")
        require(re.fullmatch(r"(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}", p["mac"])
                and int(p["mac"][:2], 16) % 2 == 0, "Expected unicast MAC")
        uuid.UUID(p["vm_uuid"])
        serials = p["disk_serials"]
        require(set(serials) == {"scsi0", "scsi1", "scsi2"} and len(set(serials.values())) == 3
                and all(re.fullmatch(r"[A-Za-z0-9]{1,20}", v) for v in serials.values()),
                "Invalid disk serials")
        net = ipaddress.IPv4Network(p["lab_network"])
        ip = ipaddress.IPv4Address(p["address"])
        require(net.is_private and net.network_address < ip < net.broadcast_address
                and not net.overlaps(ipaddress.IPv4Network("192.168.42.0/23"))
                and ipaddress.IPv4Address(p["bootstrap_server"]) not in net, "Invalid lab subnet")
        require(self.remote("hostname", "-s").strip() == p["proxmox_node"], "Wrong node")
        bridge = p["bridge"]
        require(re.fullmatch(r"vmbr[1-9][0-9]*", bridge), "Invalid lab bridge")
        links = json.loads(self.remote("ip", "-j", "addr", "show", "dev", bridge))
        require(len(links) == 1 and not any(a["scope"] == "global"
                for a in links[0]["addr_info"]), "Routed bridge")
        ports = json.loads(self.remote("ip", "-j", "link", "show", "master", bridge))
        # After teardown the isolated bridge can legitimately have no members.
        self.remote("test", "-d", f"/sys/class/net/{bridge}/bridge")
        require(all(re.fullmatch(r"tap(?:6[0-9]{2}|700)i[0-9]+", r["ifname"])
                              for r in ports), "Unexpected lab bridge member")
        store = p["bootstrap_storage"]
        require(re.fullmatch(r"[A-Za-z0-9_-]+", store)
                and p["bootstrap_mount"] == "/mnt/pve/" + store, "Invalid datastore")
        mount = json.loads(self.remote("findmnt", "-J", "-M", p["bootstrap_mount"],
                                       "-o", "SOURCE,FSTYPE,OPTIONS"))["filesystems"]
        require(len(mount) == 1 and mount[0]["source"] == p["bootstrap_source"]
                and mount[0]["fstype"] in ("nfs", "nfs4")
                and "addr=" + p["bootstrap_server"] in mount[0]["options"].split(","),
                "Wrong bootstrap NFS mount")
        probe = f"{store}:{self.vmid}/vm-{self.vmid}-disk-0.raw"
        require(self.remote("pvesm", "path", probe).strip()
                == f'{p["bootstrap_mount"]}/images/{self.vmid}/vm-{self.vmid}-disk-0.raw',
                "Proxmox datastore path differs from verified mount")
        self.nic = f'virtio={p["mac"].upper()},bridge={bridge}'
        self.marker = f'trueNAS-lab-{self.vmid}-{p["vm_uuid"]}'
        self.media = f"local:iso/{VERSION}-magrathea.iso"

    def disk(self, slot):
        size = 32 if slot == "scsi0" else 24
        p = self.profile
        return f'{p["bootstrap_storage"]}:{size},format=raw,serial={p["disk_serials"][slot]}'

    def prepare(self):
        path = self.remote("pvesm", "path", self.media).strip()
        require(path == f"/var/lib/vz/template/iso/{VERSION}-magrathea.iso", "Wrong ISO path")
        # No overwrite of existing media, even on a digest mismatch.
        if self.remote("sh", "-c", 'test -e "$1" && echo present || echo missing',
                       "check", path).strip() == "missing":
            self.change("download and verify vendor ISO", "sh", "-ec", """
                tmp=$(mktemp "$1.XXXXXXXX")
                trap 'rm -f "$tmp"' EXIT
                curl -fsSL --proto '=https' --proto-redir '=https' --max-time 360 -o "$tmp" "$2"
                printf '%s  %s\n' "$3" "$tmp" | sha256sum -c -
                ln "$tmp" "$1"
            """, "fetch", path, URL, SHA256)
        if self.apply or not self.changes:
            require(self.remote("sha256sum", path).split()[0] == SHA256, "ISO digest mismatch")
        self.change("create boot-only appliance", "qm", "create", self.vmid,
                    "--name", self.profile["name"], "--description", self.marker,
                    "--smbios1", "uuid=" + self.profile["vm_uuid"], "--ostype", "l26",
                    "--memory", 8192, "--cores", 2, "--agent", "enabled=1",
                    "--net0", self.nic, "--scsihw", "virtio-scsi-single",
                    "--scsi0", self.disk("scsi0"), "--ide2", self.media + ",media=cdrom",
                    "--boot", "order=ide2;scsi0")
        if self.apply:
            self.validate(self.config(), installer=True)
        self.change("start vendor installer", "qm", "start", self.vmid)

    def validate(self, config, installer=False):
        self.identity(config)
        require(config.get("description", "").strip() == self.marker, "Unmanaged VM")
        devices = {k for k in config if re.fullmatch(r"net\d+", k)}
        require(devices == {"net0"} and config["net0"] == self.nic, "Unexpected NIC")
        require(not any(k.startswith(("hostpci", "usb", "args", "hookscript", "unused",
                                      "efidisk", "tpmstate", "virtiofs", "lock")) for k in config),
                "Unexpected override or attached device")
        disks = {k for k in config if re.fullmatch(r"(scsi|ide|sata|virtio)\d+", k)}
        if installer:
            require(config["ide2"].split(",")[0] == self.media and disks == {"scsi0", "ide2"},
                    "Expected only installer and boot disk")
            disks.remove("ide2")
        require("scsi0" in disks and disks <= set(self.profile["disk_serials"]), "Unexpected disks")
        for slot in disks:
            parts = config[slot].split(",")
            require(parts[0].startswith(f'{self.profile["bootstrap_storage"]}:{self.vmid}/')
                    and "serial=" + self.profile["disk_serials"][slot] in parts,
                    "Disk identity mismatch")
            path = PurePosixPath(self.remote("pvesm", "path", parts[0]).strip())
            require(path.is_relative_to(self.profile["bootstrap_mount"]) and ".." not in path.parts,
                    "Disk outside bootstrap datastore")

    def installed(self):
        p = self.profile
        require(self.guest("cat", "/sys/class/dmi/id/product_uuid").lower()
                == str(uuid.UUID(p["vm_uuid"])), "Wrong guest")
        require(self.call("system.version") == VERSION, "Wrong version")
        disks = self.call("disk.query")
        boot = [d["name"] for d in disks if d["serial"] == p["disk_serials"]["scsi0"]]
        require(len(boot) == 1 and boot == self.call("boot.get_disks"), "Wrong boot disk")
        require(not self.call("pool.query"), "Existing pool requires recovery workflow")
        require(not self.call("interface.has_pending_changes"), "Pending network changes")
        interfaces = self.call("interface.query")
        require(len(interfaces) == 1, "Expected one interface")
        nic = interfaces[0]
        prefix = ipaddress.ip_network(p["lab_network"]).prefixlen
        desired = [{"type": "INET", "address": p["address"], "netmask": prefix}]
        if nic["aliases"] == desired and not nic["ipv4_dhcp"]:
            return
        require(not nic["aliases"], "Existing static addresses require manual review")
        self.changes.append("set isolated static address")
        if self.apply:
            self.call("interface.update", nic["name"], {"ipv4_dhcp": False, "aliases": desired})
            try:
                self.call("interface.commit", {"rollback": True, "checkin_timeout": 120})
                links = json.loads(self.guest("ip", "-j", "-4", "addr", "show", "dev", nic["name"]))
                require([(a["local"], a["prefixlen"]) for a in links[0]["addr_info"]]
                        == [(p["address"], prefix)], "Static address did not come up")
                require(self.call("interface.checkin_waiting"), "Rollback timer expired")
                self.call("interface.checkin")
            except Exception:
                self.call("interface.rollback")
                raise

    def run(self, stage, apply):
        require(type(apply) is bool, "Expected boolean apply")
        if stage == "verify":
            require(not apply, "Verification is read-only")
            return self.inspect()
        require(stage in ("install", "boot", "attach", "storage"), "Unknown stage")
        require(self.profile.get("mode") == "lab", "Only verify supports existing systems")
        self.preflight()
        self.apply = apply
        rows = json.loads(self.remote("pvesh", "get", "/cluster/resources", "--type", "vm",
                                      "--output-format", "json"))
        match = [r for r in rows if r["vmid"] == self.vmid]
        if not match:
            require(stage == "install", "Create the appliance first")
            require(not any(r.get("name") == self.profile["name"] for r in rows),
                    "VM name already exists")
            endpoint = "/nodes/{}/storage/{}/content".format(
                self.profile["proxmox_node"], self.profile["bootstrap_storage"])
            volumes = json.loads(self.remote("pvesh", "get", endpoint, "--content", "images",
                                             "--vmid", self.vmid, "--output-format", "json"))
            require(not volumes, "VM ID still owns storage")
            return self.prepare()
        require(len(match) == 1 and match[0]["node"] == self.profile["proxmox_node"]
                and match[0]["type"] == "qemu", "Wrong VM target")
        config = self.config()
        installer = "ide2" in config
        self.validate(config, installer)
        if stage == "install":
            if installer and match[0]["status"] == "stopped":
                require(False, "Stopped installer found. Check the console before choosing boot")
            return
        if stage == "boot":
            if installer:
                require(match[0]["status"] == "stopped", "Shut down the completed installer first")
                self.change("detach ISO", "qm", "set", self.vmid, "--delete", "ide2",
                            "--boot", "order=scsi0")
            if match[0]["status"] == "stopped":
                self.change("boot installed appliance", "qm", "start", self.vmid)
            return
        require(not installer and match[0]["status"] == "running", "Boot without installer first")
        if stage == "attach":
            self.installed()
            for slot in ("scsi1", "scsi2"):
                if slot not in config:
                    self.change("allocate " + slot, "qm", "set", self.vmid, "--" + slot, self.disk(slot))
            return
        storage = Appliance(self.profile)
        disks = storage.verify()
        storage.configure(disks)
        self.changes = storage.changes.copy()
        if self.changes and apply:
            storage.changes.clear()
            storage.apply = True
            storage.configure(storage.verify())
            storage.apply = False
            storage.changes.clear()
            storage.configure(storage.verify())
            require(not storage.changes, "Storage did not converge")


if __name__ == "__main__":
    try:
        request = json.load(sys.stdin)
        builder = Builder(request["profile"])
        with appliance_lock(builder):
            builder.run(request["stage"], request["apply"])
        print(json.dumps({"changes": builder.changes, "applied": request["apply"]}))
    except (ValueError, KeyError, TypeError, IndexError, OSError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc) if type(exc) is ValueError else "Appliance check failed")
