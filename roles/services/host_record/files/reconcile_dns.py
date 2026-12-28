"""Reconcile one declared host A/PTR using the existing BIND DDNS key."""
import ipaddress
import re
import subprocess
import sys


def main():
    fqdn = sys.argv[1].rstrip('.') + '.'
    ip = str(ipaddress.IPv4Address(sys.argv[2]))
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]*\.", fqdn):
        raise ValueError("Invalid FQDN")
    zone = fqdn.split('.', 1)[1]
    ptr = ipaddress.ip_address(ip).reverse_pointer + '.'
    reverse_zone = ptr.split('.', 1)[1]
    conf = open('/etc/bind/named.conf.local').read()
    match = re.search(r'key\s+"kea-ddns-key"\s*\{[^}]*secret\s+"([^"]+)"', conf, re.S)
    if not match:
        raise RuntimeError("Existing DDNS key unavailable")

    def query(name, kind):
        return subprocess.check_output(
            ['dig', '@127.0.0.1', '-p', '5353', '+short', name, kind], text=True
        ).split()

    changed = False
    for name, kind, value, origin in ((fqdn, 'A', ip, zone), (ptr, 'PTR', fqdn, reverse_zone)):
        current = query(name, kind)
        if current == [value]:
            continue
        if current:
            raise RuntimeError("Existing DNS record conflicts; refusing replacement")
        commands = (f"server 127.0.0.1 5353\nkey hmac-sha256:kea-ddns-key {match.group(1)}\n"
                    f"zone {origin}\nprereq nxrrset {name} {kind}\n"
                    f"update add {name} 300 {kind} {value}\nsend\n")
        subprocess.run(['nsupdate'], input=commands, text=True, check=True, capture_output=True)
        if query(name, kind) != [value]:
            raise RuntimeError("DNS response did not match desired record")
        changed = True
    print("changed" if changed else "unchanged")


if __name__ == '__main__':
    try:
        main()
    except Exception:
        print("Host DNS reconciliation failed; check conflict and BIND authorization", file=sys.stderr)
        sys.exit(1)
