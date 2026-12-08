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
- Provide **two separately managed lab services**: block storage for lab VM
  disks and an NFS export for synthetic roaming homes. An NFS home mount does
  not prove VM disk backing. The lab block target must not share a volume,
  export, or credentials with production or with the home dataset.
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
   and decisions in `WORKLOG.md` on `work-log`; keep exact targets, secrets
   and command output in private profiles or logs. Stop on overlap, insufficient
   headroom or unverified backing. Confirm the VM-disk protocol and a lab-only
   initiator before building the block target. The unnumbered lab bridge does
   not itself give the Proxmox host storage access. Do not add a production route
   or change the host's networking to make the test work.
3. **Install and reconcile.** Use verified vendor install media and the
   release-supported appliance API. Use one service entrypoint with private
   profiles. The default is plan-only; before mutation, verify the exact
   appliance, version, lab boundary, pool and new disk identities. Refuse
   production profiles and unrelated resources; no implicit pool import,
   disk wipe, or replacement. Separate installation from configuration.
4. **Prove the two storage paths independently.** Attach a single disposable
   iSCSI LUN from inside a disposable VM on the isolated lab bridge. Confirm
   the guest sees a block device with the expected target identity, write a
   sentinel, reboot the guest, and read it back. Proxmox continues to back
   the guest's boot disk from bootstrap storage. Never migrate an existing
   disk as a probe. For homes, use only the lab NFS name and the Magrathea IPA identities
   and automount maps. Record NFS version, authentication, numeric UID/GID
   and ACL behavior; do not copy legacy permissions. On the Ubuntu and Rocky
   test clients, verify each user sees their own file on both clients and
   cannot read or write the other user's private home.
5. **Prove recovery, then review.** Test a native config restore separately
   from synthetic data recovery. Keep exported configuration, recovery keys
   and other secret material private. Record the exact revision, repeat-run
   changes, and redacted evidence. Leave destructive teardown separate.

## Exit gate

- [ ] Offline schema/syntax and wrong-appliance, wrong-pool, and out-of-scope
  refusal tests pass before any live apply.
- [ ] Live tests prove lab-only VM block backing and lab-only NFS homes.
- [ ] Repeat run converges; recovery evidence covers config and data separately.
- [ ] TrueNAS is reviewed on `acceptance/59-bootstrap-truenas`. IPA, TrueNAS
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

The playbook configures only the storage resources. The IPA DNS record,
POSIX home ownership, client enrollment, and recovery tests are separate
steps. NFS uses AUTH_SYS with root squashing in this lab. IPA and SSSD
provide the UID and GID the clients send. Access is restricted to the
two declared lab clients. Set up a dedicated CHAP credential in TrueNAS
and on the disposable initiator before applying the playbook. Put its numeric
`iscsi_chap_tag` in the private lab profile. The target also restricts
the initiator address and IQN. An existing unauthenticated target
requires a separate migration before it can pass the playbook checks.

Set `nfs_policy_managed: true` in the storage profile when using
`truenas_nfs.yaml` to manage the export and service. Run the storage
play first to prepare the datasets, then apply the NFS policy.

[pr]: https://github.com/denebeim/mostly-harmless/pull/67
[bootstrap]: https://github.com/denebeim/mostly-harmless/issues/59
[recovery]: https://github.com/denebeim/mostly-harmless/issues/60
[foundation]: https://github.com/denebeim/mostly-harmless/blob/main/docs/bootstrap-lab/foundation.md
[policy]: https://github.com/denebeim/mostly-harmless/pull/75
