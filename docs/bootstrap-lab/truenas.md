# Magrathea TrueNAS service playbook

Implementation and acceptance brief for [PR #67][pr], [bootstrap #59][bootstrap],
and [appliance recovery #60][recovery]. The [foundation][foundation] is merged.
IPA is on its own acceptance branch; its follow-up policy PR is [#75][policy].
No TrueNAS install, apply, or live verification is claimed here.

## Scope and storage boundaries

- Build one disposable TrueNAS appliance in Magrathea. Start with the same
  TrueNAS release train as the existing appliance, after verifying the live
  version and official install media. Pin and verify the media checksum. Do not
  use the generic Linux package baseline.
- Boot the appliance and back its lab data disks from the **existing dedicated
  Magrathea bootstrap datastore**. Use new virtual disks only. The lab TrueNAS
  appliance must not store its own disks on storage it exports.
- Provide two dedicated datasets and NFS exports for Proxmox VM images and
  synthetic roaming homes. Only the designated lab Proxmox node can mount
  the VM-images export.
- Leave the legacy NAS, pools, shares, passthrough, production storage and home
  directories untouched. Do not import existing pools or copy production data.
  Keep PBS recovery and any existing-machine rollout out of this PR.
- Keep target addresses, DNS authority, addressing policy, storage identity,
  and credential references in environment profiles. Magrathea uses lab
  IPA DNS and static addresses. Deepthot uses BIND for DNS, Kea for DHCP,
  and IPA for identity and automount. TrueNAS configuration must support
  either arrangement without changes to the playbook.

## Controller sequence

1. **Discover read-only.** From the LAN controller, read the current work log
   and inspect the Proxmox allocation, free VM IDs, bridge membership, datastore
   headroom and lab IPA health. Check the reference appliance's version and
   storage protocol without collecting credentials or changing it. Verify the
   actual Magrathea automount target against the private IPA policy profile.
2. **Pin the lab plan before writes.** Choose an unused allowed VM ID and
   static lab address, a single isolated NIC, dedicated boot/data disk IDs,
   storage limits, and a verified appliance identity. Record the allocation
   and decisions in the issue checkpoint. Keep private configuration out of
   Git and the issue. The unnumbered lab bridge does not give the Proxmox
   host storage access. Use an isolated nested Proxmox node on that bridge.
3. **Install and reconcile.** Use verified vendor install media and the
   release-supported appliance API. Use one service entrypoint with private
   profiles. The default is plan-only; before mutation, verify the exact
   appliance, version, lab boundary, pool and new disk identities. Refuse
   production profiles and unrelated resources; no implicit pool import,
   disk wipe, or replacement. Separate installation from configuration.
4. **Prove the two storage paths independently.** On the isolated Proxmox node,
   add the dedicated NFSv4.2 export as image storage. Create a disposable VM
   disk there, write a sentinel from the guest, stop and boot it again, and
   verify the data persists. Verify an unrelated lab client is denied the
   images export. For homes, use synthetic IPA identities with consistent
   numeric UID/GID. Verify each user sees their own files from the authorized
   lab clients and is denied access to the other user's private home.
5. **Prove recovery, then review.** Test a native config restore separately
   from synthetic data recovery. Keep exported configuration, recovery keys
   and other secret material private. Record the exact revision, repeat-run
   changes, and redacted evidence. Leave destructive teardown separate.

## Exit gate

- [ ] Offline schema/syntax and wrong-appliance, wrong-pool, and out-of-scope
  refusal tests pass before any live apply.
- [ ] Live tests prove NFS-backed Proxmox VM disks and IPA roaming homes.
- [ ] Repeat run converges; recovery evidence covers config and data separately.
- [ ] TrueNAS is reviewed on its dedicated acceptance branch. IPA, TrueNAS
  and PBS are tested together before one combined PR to `main`. No
  service-only merge to `main` and no production run.

## Running the storage playbook

Use the [example profile](truenas-profile-example.yml) to prepare a private profile for the installed lab
appliance. Install the vendor ISO onto the boot disk before attaching the
two new data disks. Enable the Proxmox guest agent for the lab appliance
and configure the static address in the TrueNAS console. Keep the hypervisor
SSH key and the appliance admin credential in the controller's private
configuration. The playbook uses the pinned hypervisor SSH host key and
invokes the release's middleware CLI through the guest agent.

Run the read-only plan before requesting apply. Apply only proceeds when
the VM, boot disk, both data disks, network, and independent datastore match
the profile. If it finds a resource with conflicting settings, it stops
before making changes.

```sh
ansible-playbook -i localhost, truenas_storage.yaml -e @/private/truenas-lab.yml
ansible-playbook -i localhost, truenas_storage.yaml -e @/private/truenas-lab.yml \
  -e '{"truenas_apply":true}'
```

Set `vm_storage: nfs` for a fresh installation. The storage play prepares both
POSIX datasets, enables NFSv4, and starts NFS. Homes use AUTH_SYS and root
squashing. IPA and SSSD supply the UID and GID that authorized clients send.
The VM-images export uses AUTH_SYS with an explicit root-to-root mapping
for the single declared lab Proxmox IP, which lets Proxmox create disk files.
DNS, IPA enrollment, automount maps, and home directory ownership are
separate steps.

Set `nfs_policy_managed: true` if `truenas_nfs.yaml` will own both NFS exports
and the NFS service. Run the storage play first to prepare both datasets,
then apply a private lab policy with the same separate client scopes.
Legacy experimental profiles that omit `vm_storage` retain their iSCSI
behavior and required CHAP credential.

[pr]: https://github.com/denebeim/mostly-harmless/pull/67
[bootstrap]: https://github.com/denebeim/mostly-harmless/issues/59
[recovery]: https://github.com/denebeim/mostly-harmless/issues/60
[foundation]: https://github.com/denebeim/mostly-harmless/blob/main/docs/bootstrap-lab/foundation.md
[policy]: https://github.com/denebeim/mostly-harmless/pull/75
