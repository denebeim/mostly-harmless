# IPA service playbook

Draft work package for [#59](https://github.com/denebeim/mostly-harmless/issues/59).
Blocked on [foundation PR #66](https://github.com/denebeim/mostly-harmless/pull/66).
This document is an implementation brief, not a completed playbook or test result.

## Scope
Build one repeatable IPA server entrypoint for an isolated new server or an
explicitly identified existing server. Do not reuse client enrollment as server
bootstrap. Preserve existing users, groups, numeric IDs, maps and DNS ownership.
For the lab, serve only its own DNS and realm; use static addresses, synthetic
users and no DHCP. Production IPA version upgrades are deferred in #59.

## Deliverables
- Validate intended realm/FQDN, clock, DNS, host identity and existing installation
  before mutation. Never initialize an already configured server in existing mode.
- Manage the agreed users/groups, automount maps and policy without replacing
  unrelated entries or duplicating identities. Keep credentials out of Git/logs.
- Document and test version-appropriate identity backup and restore. Give the lab
  two synthetic principals and export numeric identity and automount expectations
  for TrueNAS and acceptance.

## Exit gate
- [ ] Offline syntax, schema and wrong-target refusal tests.
- [ ] On the authorized lab: bootstrap, rerun with no unplanned changes, authenticate
  and verify DNS, numeric identity, automount and recovery evidence.
- [ ] Existing profile renders the same service entrypoint without server
  reinitialization, a package/version upgrade, or a DNS ownership change.
