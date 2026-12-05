# Bootstrap foundation: current-state inventory and gaps

This is the baseline to compare against [the desired design](foundation.md),
not the design itself. It uses repository evidence from the base of #66, not
live host inspection. No target was contacted or provisioned. Do not promote
dated handoff notes into asserted current state or copy private inventory
values into this public file.

## What the repo establishes, and what remains unknown

| Area | Recorded or visible in repo | Gap to verify or close |
| --- | --- | --- |
| DNS and identity | [Handoff][handoff] records standalone BIND and Kea on Services, with IPA for identity and automount. | Confirm current authority and dependency paths. Some older notes/comments describe Pi-hole; do not take those as current DNS ownership. Identify lab-only forward and reverse zones and ensure no production dependency. |
| IPA server and clients | [IPA tasks][ipa] provision a client with an APT baseline and hard-code the existing domain, realm and automount location. They do not bootstrap an IPA server. | Capture current server topology, version, identity ranges, maps, policy and recoverability. Separate server bootstrap from client enrollment; verify the Ubuntu and Rocky client paths independently. |
| TrueNAS | [#60][appliances] calls for vendor-specific build and recovery rather than generic Linux/cloud-init provisioning. | Identify version, appliance/VM identity, boot and data devices, passthrough and pool ownership, datasets, export/ACL policy and independent restoration coverage. Do not infer live settings from #60. |
| PBS | [#59][issue] calls for backup and restore, but does not establish current datastore backing or recovery coverage. | When we started working on this PBS was dead.  I believe it's currently backing up to the HoG zfs cluster.  Eventually plans are to keep periodic backups to the mergefs array of usb spinning iron we have. Verify version, datastore and mount identities, capacity, ACLs, schedules, verify/prune/GC policy, keys and independent recovery path. Test real restoration, not just a successful backup job. |
| VM lifecycle | [Create-VM play][vm] and its [helper][helper] are for general guest provisioning; the helper supplies LAN defaults if fields are omitted. The [generic guest baseline][base] uses APT. | A new lab target needs explicit isolation and a validated plan before boot. An existing target needs guarded in-place configuration, not generic VM provisioning. Do not reuse APT or cloud-init assumptions for Rocky or TrueNAS. |

## Private worksheet

One row per service or VM, including both lab clients once selected. Keep raw
output, exact endpoints, credentials, recovery artifacts and case-specific
hardware/storage mappings out of this repository.

| Field | Record |
| --- | --- |
| Provenance | Observed at UTC; who observed; live read-only, repo record, or historical; private evidence reference |
| Identity and version | VM and independent guest/appliance identities, distro or appliance release, service versions, owner and intended role |
| Network | Actual interfaces, bridge/VLAN, routes, resolvers, authoritative zones, reachable dependencies and where isolation is enforced |
| Data and policy | Mount/device/pool/dataset identity, capacity and headroom, permissions and numeric IDs, managed vs. externally owned settings |
| Recovery | Backup location/coverage, data excluded by snapshots, native config/key recovery, independent restore target and last actual restore evidence |
| Gap disposition | Preserve, manage, change after approval, deliberately out of scope, or not verified |

Treat unknown as unknown. Keep baseline observations and their dates intact
while editing the desired state. For each proposed change, record the
difference and the verification needed before an implementation review.

[issue]: https://github.com/denebeim/mostly-harmless/issues/59
[appliances]: https://github.com/denebeim/mostly-harmless/issues/60
[handoff]: ../../HANDOFF.md
[ipa]: ../../roles/machines/ipa/tasks/main.yml
[vm]: ../../create_vm.yaml
[helper]: ../../roles/proxmox/create_vm/files/manage_vm.py
[base]: ../../roles/machines/base/tasks/main.yml
