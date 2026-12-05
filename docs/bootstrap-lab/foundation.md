# Bootstrap foundation: Magrathea target design

**Review draft for Joy to edit.** Describe what you want the lab and eventual
in-place configuration to do here. Record what exists today in the separate
[current-state inventory](current-state.md); observations there do not set defaults
here. This is the design review for checkpoints 1 and 2 of [#59][issue].
It approves no allocation or live changes.

## Target behavior

1. Build three new, isolated lab servers in order: IPA, TrueNAS, then PBS.
   Use static IPs in a separate CIDR and no DHCP. Lab IPA is authoritative for
   the internal DNS domain `magrathea.deepthot.org`. Do not publish this zone
   in public DNS. Lab DNS and identity are separate from production. Production BIND and Kea
   keep their jobs. No production data, accounts, or credentials in the lab.
2. Configure real roaming homes in the lab: IPA owns identities and automount
   maps; TrueNAS serves the home data. With two synthetic non-admin users,
   the same user sees the same home from Ubuntu and Rocky, with the same
   numeric UID/GID. One user cannot read or write the other's private home.
   NOTE: current system puts homes on h2gt2g, that's where they'll remain.
   The space issue will be resolved later.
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
| Lab name, DNS domain, realm and segment | **Magrathea**, using `magrathea.deepthot.org` internally. Proposed Kerberos realm: `MAGRATHEA.DEEPTHOT.ORG`. Keep the CIDR and bridge/VLAN selection in private variable files. No production routes. |
| Controller access and package sources | Define explicit controller access and package egress before choosing the build path; no implicit default route or dependency on production DNS. |
| IPA server image  | Should be based on rocky unless there's a supported ubuntu/debian version.  There hasn't been one in the past. |
| Home export and access policy | Private export, consistent numeric IDs, and IPA/autofs maps. NFS v4 version and authentication policy explicitly; do not copy legacy export options without review. JAD: I've always been horrible at setting this up, so I've usually just hacked it.  This time I'd like it to use the best practices.  I'm going to enlist the help of AIs to get me up to speed here.|
| Capacity and datastore backing | Allocate a block from the current NAS for the lab.  The lab should treat this as a drive.  I don't think we'll need to get fancy with raid and stuff, just allocate vms out of this block. |
| Existing-machine config ownership | Opt in to specific settings per service. Anything not declared managed stays untouched. Exact targets, versions, capacity and backup/snapshot coverage come from the read-only inventory. If the AIs find any features Joy might find interesting discuss it with her before implementing.  It's hard to keep up with all this stuff.|

## Variable-file contract

These are proposed inputs, not executable inventory or field names frozen in
code. Keep actual inventory, target identifiers and secret values private.
Source-controlled examples should use synthetic values and secret references.

| Group | Required inputs |
| --- | --- |
| Selection | Explicit profile and action (`lab/create` or `existing/configure`); service and target; lab allocation intent or expected existing VM and independently verified guest or appliance identity. Maybe consider a bring up fresh system, test, and replace old one? |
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

- [x] Joy edits or accepts this target design. No playbook or preflight behavior is committed before this review.
- [ ] Complete read-only discovery against authorized sources and record private evidence.
- [ ] Agree the profile schema; add synthetic fixtures and tests for missing, ambiguous and wrongly targeted input.
- [ ] Confirm the redacted plan for both modes before allocating anything.

[issue]: https://github.com/denebeim/mostly-harmless/issues/59
[acceptance]: https://github.com/denebeim/mostly-harmless/pull/70
[existing]: https://github.com/denebeim/mostly-harmless/pull/71
