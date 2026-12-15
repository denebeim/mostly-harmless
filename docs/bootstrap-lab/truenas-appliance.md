# Rebuilding TrueNAS and checking the media gateway

Use [truenas.yaml](../../truenas.yaml) instead of the cloud image workflow.
The controller needs pinned SSH access to Proxmox. Keep the private profile
and recovery material outside Git. No stage deletes a VM or imports a pool.

## New lab appliance

Start with the [storage example](truenas-profile-example.yml). Add a unique
`name` inside `truenas_profile`. Pin the node, VM UUID, serials, MAC, IP,
bridge, NFS source and actual mounted server address. Recheck that the VM ID,
MAC and IP are available. Check free space for 32 GiB of boot storage and two
24 GiB data disks. The bootstrap share must be independent of the new guest.
A production recovery needs storage independent of the failed production NAS.

Plan one stage at a time. For example, with a private profile on the controller,

```sh
ansible-playbook -i localhost, truenas.yaml --check \
  -e @private/appliance.yml -e truenas_stage=install
```

To apply a reviewed lab stage, remove `--check`, pass
`-e '{"truenas_apply":true}'` and supply `-e truenas_confirm_uuid="$VM_UUID"`.
Repeat with the appropriate stage. Inspect the console after any interruption.

1. **install** checks the isolated bridge and datastore, verifies or downloads
   the [vendor ISO](https://download.truenas.com/TrueNAS-SCALE-ElectricEel/24.10.2.4/),
   creates a VM with only its boot disk and starts the installer. The pinned
   SHA-256 matches the vendor checksum for the lab release.
   In the console select the boot disk, set administrator access and shut
   down after installation. Never attach data disks to the installer.
2. **boot** detaches the ISO and starts the installed system. Confirm the
   guest agent is responding and sign in to verify administrator access.
3. **attach** checks the guest UUID, version, boot serial and pool state.
   It can set the sole lab NIC's static address with timed rollback. It
   refuses a conflicting static address. Confirm access from a lab peer.
   It adds new virtual disks only. Verify both serials before proceeding.
4. **storage** uses the [existing lab storage contract](truenas.md).
   This branch requires the dedicated CHAP credential on the appliance.
   For NFS-only provisioning follow issue #94 separately. Do not substitute
   a production pool. Repeat the plan and check for zero changes.
5. **verify** is the read-only default. Provide the expected `pool_guid`
   and a nonempty list of `expected_exports` in addition to the host, node,
   VM ID, name, UUID, version, pool and address. Compare with independently
   retained recovery records. Test permissions and I/O from a client.

## Recovering an existing NAS

Keep the storage controller disconnected during boot-disk restoration.
Restore the verified boot backup or install the matching vendor release on
an independent disk and restore the saved TrueNAS configuration and keys.
Check controller identity, disk serials and pool GUID before reconnecting
the controller with the VM off. Use the vendor import workflow only if
needed. Stop if asked to initialize a disk. Run **verify** and the NFS
policy check. The lab stages cannot perform production recovery. A boot
backup alone cannot restore lost data on a passed-through pool.

## Optional media handoff

The [mergerfs play](../../mergerfs.yaml) targets one `media_gateway`
inventory host after **verify** with `truenas_media: true`. Pin `media_node`
to its short hostname and `media_servers` to a mapping of each branch path
to its list of approved NFS server IPs. During renumbering include both
verified TrueNAS addresses. The existing branch mounts must be available.

| Path on Heartogold | Source |
| --- | --- |
| /srv/san/video | san:/volume1/video (NFS 4.1) |
| /srv/san2/video | san2:/mnt/heartogold/video (NFS 4.2) |
| /srv/media/video | mergerfs, in the order above |

Run `mergerfs.yaml` separately with `media_prepare: true` and
`media_confirm_node` matching the gateway to install utilities and record
the union in fstab. It leaves live mounts alone. Mount the union only after
checking both branches. Review the NFS export client scope and require
mountpoint protection. Verification checks the union type, fstab order
and export. Confirm the live branch contents and client permissions
separately before changing IPA.

## Switching Plex and Arr

Wait for the copy to finish and verify both trees. Test the gateway export
at a temporary client mount with the application identities. Verify reads,
writes, ownership and rename behavior before routing normal traffic there.
Keep the IPA wildcard for other shares. Review the [explicit video key](media-policy-example.yml)
in the private IPA policy with `ipa_policy.yaml --check`. An explicit key
affects every client using the default map. The separate hog-* keys in
issue #97 serve a different purpose.

Stop writers and Plex, release old mounts and refresh the client automounter
and SSSD map caches. Trigger /media/auto/video and verify the gateway source
before restarting services. Recreate Arr containers if they retain old bind
mounts. Verify their mount namespaces and Plex playback of movies and TV.
A reboot is optional. To roll back, remove only the video override in IPA,
refresh the clients and verify the original wildcard mount before restarting.
Omitting the key from the additive policy does not remove it.
