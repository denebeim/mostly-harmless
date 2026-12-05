# Proxmox Backup Server service playbook

Draft work package for [#59](https://github.com/denebeim/mostly-harmless/issues/59).
Blocked on [foundation PR #66](https://github.com/denebeim/mostly-harmless/pull/66).
This document is an implementation brief, not a completed playbook or test result.

## Scope
Use one repeatable PBS service entrypoint with profile-specific backing,
trust and authorization. Start with independently recoverable lab backing; any
TrueNAS-backed datastore needs separate qualification before adoption.

## Deliverables
- Validate server identity, datastore path/mount and underlying device identity,
  write permissions, free capacity and dependency readiness before touching data.
  Fail if a mounted datastore is missing; never fall back to writing the root FS.
- Configure least-privilege client credentials, TLS trust, datastore policy and
  verification. Do not prune, GC or overwrite existing recovery points while adopting.
- Describe an independent PBS recovery route, with keys and trust material kept
  privately, and make the backup/restore hooks available to the acceptance package.

## Exit gate
- [ ] Offline syntax, schema and wrong-mount/identity refusal tests.
- [ ] On the authorized lab: prove least-privilege access, take and verify a
  disposable guest backup, restore it to a different target, and boot it.
- [ ] Repeat configuration without unplanned changes or altered backup history.
  Integrated lab checks require the IPA and TrueNAS playbooks.
