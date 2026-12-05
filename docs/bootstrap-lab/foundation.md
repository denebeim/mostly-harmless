# Bootstrap foundation: target design

**Review draft for Joy to edit.** Describe what you want the lab and eventual
in-place configuration to do here. Record what exists today in the separate
[current-state inventory](current-state.md); observations there do not set defaults
here. This is the design review for checkpoints 1 and 2 of [#59][issue].
It approves no allocation or live changes.

## Target behavior

1. Build three new, isolated lab servers in order: IPA, TrueNAS, then PBS.
   Use static IPs in a separate CIDR, no DHCP, and IPA as the lab's DNS.
   Lab DNS and identity are separate from production. Production BIND and Kea
   keep their jobs. No production data, accounts, or credentials in the lab.
2. Configure real roaming homes in the lab: IPA owns identities and automount
   maps; TrueNAS serves the home data. With two synthetic non-admin users,
   the same user sees the same home from Ubuntu and Rocky, with the same
   numeric UID/GID. One user cannot read or write the other's private home.
3. Give PBS an independently recoverable lab datastore and use it to verify a
   real restore to a distinct disposable target. Test home-data restore
   separately. Replace one disposable client and prove it can use the same
   identity and home without rebuilding either.
4. Use the same service playbooks for lab and existing machines. Switching
   targets changes only variable files. Keep the creation action distinct
   from service configuration: the existing profile reconciles in place and
   must never clone, reimage, replace disks or change VM hardware implicitly.
   Preserve unrelated policy and data. No production IPA version upgrade in
   this scope. Live work remains gated by [lab acceptance][acceptance] and
   the separately approved [backup/snapshot rollout][existing].

## Decisions Joy can edit before implementation

| Decision | Proposed starting point |
| --- | --- |
| Lab name, realm, CIDR and bridge/VLAN | Choose a fresh realm and isolated segment. Keep actual values in the private files. No production routes. |
| Controller access and package sources | Define explicit controller access and package egress before choosing the build path; no implicit default route or dependency on production DNS. |
| IPA server image and client releases | Choose a supported IPA server version/image; use one Ubuntu and one Rocky client, and record exact releases at acceptance. Do not pin an unverified template here. |
| Home export and access policy | Private export, consistent numeric IDs, and IPA/autofs maps. Choose the supported NFS/version and authentication policy explicitly; do not copy legacy export options without review. |
| Capacity and datastore backing | Start with separate lab-only storage and a block-backed PBS datastore. Decide whether TrueNAS-backed PBS storage is needed after qualification; no new dependency on a live pool. |
| Existing-machine config ownership | Opt in to specific settings per service. Anything not declared managed stays untouched. Exact targets, versions, capacity and backup/snapshot coverage come from the read-only inventory. |

## Variable-file contract

These are proposed inputs, not executable inventory or field names frozen in
code. Keep actual inventory, target identifiers and secret values private.
Source-controlled examples should use synthetic values and secret references.

| Group | Required inputs |
| --- | --- |
| Selection | Explicit profile and action (`lab/create` or `existing/configure`); service and target; lab allocation intent or expected existing VM and independently verified guest or appliance identity |
| Network | Explicit bridge/VLAN, addresses/prefixes, gateway or explicit no gateway, resolver, domain/realm and allowed management/package paths |
| Storage | Explicit boot and data backing, dataset or datastore, expected mount/device/pool identity, capacity floors and ownership; separate any passthrough coverage |
| Service | Supported version, managed settings allowlist, dependency endpoints, policy, secret references and service verification probes |
| Recovery | Required independent backup coverage, native restore procedure, snapshot capability and evidence reference; no production mutation without verified gates |

The controller should first render a redacted, read-only target plan. Show
target, action, network, storage, dependency and recovery prerequisites. Then
validate declared values against the authorized observations before allowing an
apply. Stop on missing values, duplicate identities or addresses, known overlap
or forbidden routes, insufficient capacity, an absent/mismatched existing target,
or an unverified required recovery prerequisite. A valid variable file alone
does not prove network isolation, storage identity, or a working backup.

## Review handoff

- [ ] Joy edits or accepts this target design. No playbook or preflight behavior is committed before this review.
- [ ] Complete read-only discovery against authorized sources and record private evidence.
- [ ] Agree the profile schema; add synthetic fixtures and tests for missing, ambiguous and wrongly targeted input.
- [ ] Confirm the redacted plan for both modes before allocating anything.

[issue]: https://github.com/denebeim/mostly-harmless/issues/59
[acceptance]: https://github.com/denebeim/mostly-harmless/pull/70
[existing]: https://github.com/denebeim/mostly-harmless/pull/71
