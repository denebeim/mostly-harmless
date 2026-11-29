# Service DNS and DHCP

Run `services.yaml` through the shared logger to converge BIND9, Kea DHCPv4 and Kea DDNS on Services. The playbook uses BIND directly on port 53 when Pi-hole is absent or disabled, and uses BIND behind an existing Pi-hole frontend on port 5353 otherwise. Kea uses the same BIND port. If Pi-hole still serves DHCP, migrate active leases or allow the old leases to expire before enabling Kea for those pools.

LAN and IoT hostnames use the private `local.deepthot.org` and `iot.deepthot.org` zones, respectively. The IoT DHCP suffix changes on lease renewal. Existing records under the previous suffix may remain until leases are renewed or stale dynamic records are reconciled. Host inventory stays in `roles/services/bind9/files/hosts.csv`. Kea and IPA continue to own their dynamic and discovery records.

## Declare records

Declare the stable service name and its records in `inventory/service-dns.yaml`. For example, a web service pointing to a LAN ingress and a different public ingress could use:

```yaml
service_dns:
  example:
    lan:
      - owner: example
        name: example.local.deepthot.org
        type: CNAME
        content: services.local.deepthot.org
    public:
      - owner: example
        name: example.deepthot.org
        type: CNAME
        content: deepthot.org
        ttl: 300
        proxied: false
```

Run the Services playbook with `--tags service_dns --check` to inspect record changes without reprovisioning Services. Run with `--tags service_dns` to apply after the backend and ingress are healthy. Full Services runs also apply declared records. For Cloudflare, supply the zone ID and a dedicated zone-scoped DNS token via `SERVICE_DNS_CLOUDFLARE_ZONE_ID` and `SERVICE_DNS_CLOUDFLARE_TOKEN` in the private controller environment. Use a read token for planning if desired, and a DNS Write token to apply. Leave ACME credentials and challenge records with the certificate client.

Existing Cloudflare records require explicit adoption by ID and an exact match on type, target, TTL and proxy status. An existing comment also needs manual review before adoption. BIND records already managed by another process need an explicit migration before using the service reconciler. To retire an owned record, keep the name, owner and type and declare `state: absent` until removal has been verified. Omitting an entry leaves its live record alone. For an A or AAAA to CNAME conversion, or the reverse, complete the explicit withdrawal first and then declare the replacement. Plan for the gap between the two runs.

The Authentik pilot still needs Cloudflare API metadata and a decision on its existing Pi-hole host override. Keep that override in place while evaluating the replacement frontend. A good first candidate is AdGuard Home as a DNS-only frontend with explicit private and reverse lookups forwarded to BIND. If client-facing filtering is optional, direct BIND avoids operating a second resolver. Keep Kea as DHCP in either case.

## Acceptance

Run on the existing Services VM and verify client-side LAN and IoT DNS, a DHCP renewal and its matching DDNS record. For a clean-start check, use isolated DHCP networking and verify BIND starts on port 53 when Pi-hole is absent. Inspect an Authentik plan with the live Cloudflare metadata before adopting or applying records. Verify Cloudflare's authoritative answers after any approved public change.
