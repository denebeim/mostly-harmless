# Existing-machine configuration and upgrade gates

Draft plan for adopting existing IPA, TrueNAS and PBS machines with the same
playbook revisions accepted in the lab, switching only variable files. This is a
plan, not rollout approval, and not a package/major-version upgrade of IPA.
Issue #59 defers production IPA version upgrades; this work may configure IPA
in place only within an independently approved scope.

## Before the maintenance window

1. Verify that the accepted lab revisions are the exact ones being considered.
   Render a redacted existing-mode change plan; compare inventory identity against
   the actual VM, guest, and datastore or pool. Check storage headroom, dependent
   workloads, break-glass access and supported upgrade paths. Stop rather than
   trying to create a missing target. Keep production BIND/Kea unchanged.
2. Review the per-service sequence, maintenance window and rollback decision
   with Joy. Apply one machine at a time; do not proceed to the next on failure.
   If recovery depends on a service being changed, prepare an independent
   recovery destination. A PBS being upgraded cannot hold its only recovery copy.

## Per machine: preserve, apply, verify, then clean up

1. **Back up first.** Complete and verify an independent, restorable machine backup
   and native service/config/data backups as applicable. Record actual coverage,
   restore instructions and evidence. For exposed storage, passthrough devices,
   appliance pools or remote datastores, do not mistake a VM-level backup or
   snapshot for data protection. Capture the required application-consistent
   restore points separately.
2. **Snapshot before changes.** Quiesce consistently as required and create and
   verify a named pre-change snapshot with a recorded ID. If the target does not
   support a safe snapshot or backup is incomplete, stop. A scoped alternative
   requires explicit owner review; never silently skip the snapshot gate.
3. **Apply and verify.** Reconcile only the intended service in place with its
   approved variable file and version scope. Verify reboot/reconnect as needed,
   health, retained data and control-plane access. IPA: identity/DNS boundaries,
   login and automount. TrueNAS: pools, datasets, exports and UID/GID/ACLs. PBS:
   datastore, backups, restore to a disposable target and scheduled jobs. Check
   dependent services and convergence.
4. **Retain on failure.** Stop if any probe, dependency or plan check fails or if
   outcome is unclear. Keep snapshots and independent backups, capture errors,
   and follow the service-specific rollback plan. Do not blindly roll back
   independently advancing replicas, datastores or shared storage.
5. **Cleanup only after success.** Record sign-off and end-of-window checks before
   removing only the snapshot this run created. Cleanup is an explicit post-success
   step, never an always-run handler. Keep independent backups per retention policy.

## Review gate

- [ ] Acceptance/regression PR passed with real evidence.
- [ ] Shared playbooks retarget in place using variable-file changes alone.
- [ ] A failed backup, snapshot, change, or health check cannot reach snapshot deletion.
- [ ] Each existing-machine run has separate owner approval and evidence.

Prerequisite: [lab acceptance and regression #70](https://github.com/denebeim/mostly-harmless/pull/70).
