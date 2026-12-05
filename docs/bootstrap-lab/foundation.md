# Bootstrap foundation: Magrathea target design

**Design review draft.** Magrathea is the lab name, spelled as in The Hitchhiker's Guide to the Galaxy.
The lab's internal DNS domain is `magrathea.deepthot.org`. Use lab IPA as
the authority; this does not request public DNS or change production BIND/Kea.
The proposed matching realm is `MAGRATHEA.DEEPTHOT.ORG`. The
[current-state inventory](current-state.md) records where things are now.
This design covers checkpoints 1 and 2 of [#59][issue]. It authorizes
neither allocation nor live changes.

## Target behavior

1. Build three new lab servers in order: IPA, TrueNAS, then PBS. Use static IPs
   on a separate segment, no DHCP, and IPA as the authority for
   `magrathea.deepthot.org`. Keep
   production BIND/Kea and identity unchanged. No production routes, accounts,
   data, or credentials in lab guests. Define controller access and package
   egress explicitly; don't inherit production DNS or a default route.
2. IPA owns lab identities and automount maps; lab TrueNAS exports synthetic
   homes over NFSv4. Test two non-admin users on one Ubuntu and one Rocky
   client: same home and numeric UID/GID for each user across both clients,
   no read or write access to the other user's private home. **Production
   homes stay on h2gt2g.** Resolving its space issue is separate work; this
   design does not migrate homes.
3. Use the existing NAS as the lab's **hypervisor storage backing**, after
   confirming capacity, quota and headroom. Reserve a bounded allocation for
   lab VMs and give guests dedicated virtual disks; they don't get NAS
   credentials, management or direct access to production exports/datasets.
   No guest RAID for this lab. Use distinct virtual disks for TrueNAS test
   data and the PBS datastore. Shared physical backing is fine for functional
   restore testing, but it does not prove survival of a NAS outage.
4. Verify a PBS backup by restoring a disposable guest to a different target
   and booting it. Independently restore synthetic home data and check
   contents, ownership and access. Rebuild one client and prove it sees the
   same identity and home. Keep machine-independent backup coverage for any
   later production rollout; a copy on the same NAS is not independent of it.
5. Retarget the same service playbooks using variable files. Existing mode
   is an explicit in-place reconcile of opted-in settings; everything else
   stays untouched. No implicit clone, reimage, pool import, disk replacement,
   or VM hardware changes. Production IPA version upgrades remain deferred.
   Live changes require [lab acceptance][acceptance] and the separately approved
   [backup/snapshot rollout][existing].

## Implementation choices and exclusions

| Topic | Decision and gate |
| --- | --- |
| FreeIPA server | Default to Rocky. Rocky 9 AppStream ships the server and integrated DNS packages; confirm the chosen release, image and template during discovery. Consider Ubuntu or Debian for the server only if that specific release has a supported server path, not merely a client package. |
| NFSv4 identity and auth | Use the selected TrueNAS release's supported IPA integration and explicit identity mapping. Prefer Kerberos-backed NFSv4; verify the supported security flavor, client credential acquisition, and numeric IDs on both distros. Use a lab-only export with root squashing and narrow client access; test wrong-user and unauthenticated access. Do not silently fall back to AUTH_SYS. Bring compatibility tradeoffs to Joy if the supported path is blocked. |
| Existing-machine policy | Capture current state first, then manage only the service settings Joy opts into. Discuss interesting optional features before implementing them; discovery is not permission to enable them. |
| Build fresh, test, then replace | Keep as a separate option to evaluate per service, not another mode of the current rollout. A candidate uses a separate identity until an approved cutover. Require tested backup/migration and rollback; never allow duplicate live identities or simultaneous writers to a pool/datastore. |

References: [Rocky 9 AppStream packages][rocky], [TrueNAS IPA integration][tnipa],
[Kerberos-backed NFS][nfs]. Check the documentation for the installed release
before choosing an appliance or export policy.

## Variable-file contract

These are proposed inputs, not executable inventory or field names frozen in
code. Keep actual operational values and credentials in private files. Use
synthetic values and secret references in published examples.

| Group | Required inputs |
| --- | --- |
| Selection | Explicit profile and action: `lab/create` or `existing/configure`; service and target; lab allocation intent or expected VM plus independently verified guest/appliance identity |
| Network | Explicit segment, static addresses/prefixes, gateway or explicit no gateway, DNS and realm, controller and package paths |
| Storage | Host backing and quota, separate boot/data volumes, expected mount/device/pool identity, capacity floors and any passthrough exclusions |
| Service | Version constraints, managed settings allowlist, dependencies, export and identity policy, secret references and verification probes |
| Recovery | Backup coverage and failure domain, service restore procedure, snapshot capability and evidence reference |

Render a redacted, read-only plan first. Reject missing or ambiguous targets,
duplicate identities or addresses, overlap or forbidden routes, insufficient
headroom, wrong or absent existing targets, or missing recovery prerequisites.
Valid input alone does not prove isolation, storage identity, or restorability.

## Review handoff

- [x] Joy supplied the design decisions.
- [ ] Joy approves the reconciled wording and the proposed exclusions.
- [ ] Complete read-only discovery with private evidence, then agree the schema
  and test both profiles and the refusal cases.
- [ ] Review both target plans and obtain allocation approval before any apply.

[issue]: https://github.com/denebeim/mostly-harmless/issues/59
[acceptance]: https://github.com/denebeim/mostly-harmless/pull/70
[existing]: https://github.com/denebeim/mostly-harmless/pull/71
[rocky]: https://download.rockylinux.org/pub/rocky/9/AppStream/x86_64/os/Packages/i/
[tnipa]: https://www.truenas.com/docs/scale/credentials/directoryservices/configipa/
[nfs]: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/epub/configuring_and_using_network_file_services/installing-nfs_exporting-nfs-shares
