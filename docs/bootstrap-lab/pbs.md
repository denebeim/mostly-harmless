# Proxmox Backup Server service playbook

Draft work package for [#59](https://github.com/denebeim/mostly-harmless/issues/59).
The [accepted foundation](https://github.com/denebeim/mostly-harmless/blob/main/docs/bootstrap-lab/foundation.md) defines the profile and storage boundaries. [PR #68](https://github.com/denebeim/mostly-harmless/pull/68) tracks implementation and lab acceptance.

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

## Datastore plan and apply

Install PBS separately. For Magrathea, give the PBS guest a dedicated data
disk on the independent bootstrap datastore. Trace the backing on Proxmox
before accepting the disk. The iSCSI LUN tested in PR #67 is a TrueNAS test
fixture and has not qualified as PBS backing. Prepare and mount the dedicated
filesystem separately. The playbook creates only a PBS datastore directory
under the pinned mount and enables verification of new backups.

Populate a private copy of the [example profile](pbs-profile-example.yml) with
the PBS hostname, machine ID, certificate SHA-256 (lowercase hex without
colons), filesystem UUID and exact device ID. Retargeting uses a separate
inventory and profile. The inventory group `pbs_target` must contain exactly
one host. Use pinned SSH host trust. The playbook rejects an unmounted path,
a root filesystem fallback, a device mismatch, a populated unregistered
datastore directory and conflicting datastore paths. It neither adopts a
populated unregistered datastore nor changes prune or garbage collection
configuration.

```sh
ansible-playbook -i /private/pbs-inventory.yml pbs_service.yaml -e @/private/pbs-profile.yml
ansible-playbook -i /private/pbs-inventory.yml pbs_service.yaml -e @/private/pbs-profile.yml   -e '{"pbs_apply":true}'
```

## Client and recovery acceptance

Create a dedicated PBS-realm client identity and private API token separately.
Set the optional `backup_token` profile field to the full token **ID**.
The playbook checks for pre-existing broad privileges or conflicting ACLs
before granting the user and token `DatastoreBackup` on the named datastore.
It checks effective permissions after apply. Configure the client to trust
the independently checked server certificate fingerprint. Keep token secret
values and any encryption or recovery keys in private storage. Token
creation, rotation, and client enrollment remain separate operations.

Record the backing disk identity and retain independent copies of the PBS
configuration, TLS material and client recovery keys. For the lab acceptance,
take and verify a backup of a disposable guest, restore it to a distinct
unused lab target, boot it and verify a sentinel. Keep the backup and original
guest available for comparison. Exercise datastore reattachment through an
explicit recovery procedure separately from normal reconciliation. No live
backup, restore or test apply is evidenced by this document.
