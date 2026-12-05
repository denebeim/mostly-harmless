# TrueNAS service playbook

Draft work package for [#59](https://github.com/denebeim/mostly-harmless/issues/59).
Blocked on [foundation PR #66](https://github.com/denebeim/mostly-harmless/pull/66).
This document is an implementation brief, not a completed playbook or test result.

## Scope
Use vendor-supported TrueNAS workflows, coordinated with #60. Use one service
entrypoint for lab and existing machine. Do not apply the generic Linux
package baseline, initialize/import an existing pool implicitly, or modify
passthrough or existing home data.

## Deliverables
- Validate appliance version and identity, boot/data layout, capacity, dataset
  identity and IPA dependency. Lab uses disposable local storage only.
- Configure lab home export and automount integration with explicit UID/GID and
  ACL semantics. Preserve unrelated paths, policies and access in existing mode.
- Document and test configuration export/restore, data recovery, and secret/key
  recovery through private references. Treat appliance config and data recovery
  as separate requirements.

## Exit gate
- [ ] Offline syntax, schema and wrong-pool/target refusal tests.
- [ ] On the authorized lab: create only the declared test dataset/export,
  verify repeat convergence, numeric ownership, explicit permissions and private
  restore evidence.
- [ ] Existing profile does not change disk/pool ownership or hardware.
  Integrated lab checks require the IPA playbook.
