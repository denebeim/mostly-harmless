# Reproduce the TrueNAS NFS configuration

[Appliance recovery #60](https://github.com/denebeim/mostly-harmless/issues/60)
tracks the existing appliance. The December 7 read-only inventory found
TrueNAS SCALE 24.10.1, one pool, six filesystem dataset records, and five NFS
exports. NFS, SSH and SMART were enabled and running. SMB, iSCSI, directory
integration, replication and scheduled snapshots were absent from the queried
configuration. Three NFS exports had no per-export host or network restriction
and all five used explicit root mappings. Review these access rules when
preparing the lab profile.

## Capture

The controller SSH connection must use a trusted Proxmox host key. The guest
agent must be running on the source. Enter the verified node, VM ID, guest UUID
and version in a private file under the `truenas_profile` variable:

```yaml
truenas_profile:
  proxmox_host: pve.example
  proxmox_node: pve
  vmid: 310
  vm_uuid: 0ef9b160-de6c-4597-8f71-70d9a88a7302
  version: TrueNAS-SCALE-24.10.1
```

Create a private controller directory first. Capture reads the NFS service
settings, service boot and running state, export paths, client restrictions,
security flavors and identity mappings. It writes an Ansible extra-vars file
with mode 0600. Keep that file outside Git.

```sh
ansible-playbook -i localhost, truenas_nfs.yaml \
  -e @/private/truenas-source.yaml -e truenas_nfs_operation=capture \
  -e truenas_nfs_capture_path=/private/truenas-nfs-policy.json
```

## Compare an existing appliance without changes

Use the same verified private source profile and the JSON file from the capture
step. The helper reads the capture as JSON and compares it with two matching
live reads of the pinned appliance. It reports changed setting names and
counts of added, missing, or changed exports. Export paths, client addresses
and mappings stay out of the report.

```sh
ansible-playbook -i localhost, truenas_nfs.yaml --check \
  -e @/private/truenas-source.yaml \
  -e truenas_nfs_operation=check \
  -e truenas_nfs_policy_path=/private/truenas-nfs-policy.json
```

A clean run reports `drift_count: 0` and `changed=0`. A difference marks the
check changed for review. This operation performs the same read-only comparison
even without Ansible's `--check`, and refuses the apply flag. The separate
reconcile operation still requires an isolated lab appliance.
[Track acceptance in #60](https://github.com/denebeim/mostly-harmless/issues/60).

## Plan and reproduce in Magrathea

Prepare the lab appliance, pool, and datasets first. The
[storage profile](truenas-profile-example.yml) supplies the VM, disk and
network pins. Copy the captured policy into a separate private lab file.
Set its version to the installed and reviewed lab release. Map the NFS bind
address to the lab VM, the exports to prepared lab datasets, and every client
to an explicit lab IP or CIDR. Use synthetic identities and review the
root and all-user mappings. Keep export paths unique and omit NFS aliases.
An empty client list is refused. Set `allow_explicit_id_mappings: true`
inside the private lab policy if you intentionally use root or all-user
mappings. When this play owns the export and service, set
`nfs_policy_managed: true` in the storage profile.

```sh
ansible-playbook -i localhost, truenas_nfs.yaml \
  -e @/private/truenas-lab.yaml -e @/private/truenas-nfs-lab.json
ansible-playbook -i localhost, truenas_nfs.yaml \
  -e @/private/truenas-lab.yaml -e @/private/truenas-nfs-lab.json \
  -e '{"truenas_nfs_apply": true}'
```

The playbook verifies the isolated VM, its backing disks and its healthy lab
pool before planning. Apply creates or updates the listed exports, reconciles
NFS settings and service state, and checks for convergence. An unlisted export
stops the run. Before applying a new lab profile, review the plan and verify
the synthetic dataset permissions. Afterward, check that the allowed client
can mount and read its sentinel and that a client outside the declared scope
is denied. Repeat apply should report zero changes.

## Full appliance recovery boundaries

For a replacement boot device, record and verify the vendor installation
media, VM hardware and boot storage, and identity of the physical storage
controller. The existing appliance owns its data disks through Proxmox PCI
passthrough. Keep a private TrueNAS native configuration export with the
password secret seed for settings such as network, local accounts, SSH and
services. Follow the [TrueNAS 24.10 native restore
procedure](https://www.truenas.com/docs/scale/24.10/scaletutorials/systemsettings/general/managesysconfigscale/)
on a compatible appliance. The native archive contains secrets and can
restore the original network identity. Keep a replacement disconnected
until its intended network state and storage ownership have been reviewed.

Pool import, encryption keys, dataset content and on-disk POSIX ownership and
ACLs have their own recovery paths. A recreated NFS export needs those recovered
datasets and matching UID/GID behavior. This playbook works with a prepared lab
pool and does not import or initialize disks.
