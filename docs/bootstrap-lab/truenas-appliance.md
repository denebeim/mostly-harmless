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

## Rebuilding production TrueNAS

Production recovery is separate from lab provisioning. Use the production VM
identity and passthrough controller recorded in the private recovery profile.
Install the recorded TrueNAS release on its boot disk. Never select the data
drives as installer targets.

After first boot, verify the controller and all four expected data drives by
serial number and capacity. Check for an importable pool before creating
anything. If the existing `heartogold` pool appears, import it and confirm its
GUID and healthy RAIDZ1 layout. Do not create a replacement pool over those
disks.

Restore the saved TrueNAS configuration after the pool is imported. Confirm
the network addresses, datasets, NFS service settings and five captured
exports. Verify client restrictions, mapping, read/write mode and paths
against the saved capture before enabling access. Start NFS and verify each
export from its intended client. Keep both LAN addresses during the address
transition. Reconnect Proxmox storage and Heartogold mounts only after the
pool and exports pass these checks.

### Creating a new pool when needed

Use this only when replacing the data drives or deliberately starting with
empty storage. First check the TrueNAS pool import screen and import listing.
If any pool is importable, stop and use the import procedure. If a disk is
missing, its serial differs, or its prior contents are uncertain, stop.
Creating a pool erases the selected disks.

1. Confirm four data drives are visible through the passed-through controller.
   Match each drive to the private inventory by serial number and capacity.
   Exclude the boot disk.
2. Confirm none of the four drives contains an importable pool. Do not wipe
   signatures to make the pool-creation option appear.
3. In TrueNAS, create pool `heartogold` using the four verified data drives
   in one RAIDZ1 vdev. Do not add cache, log, spare, special or dedup devices
   unless the recovery inventory records them.
4. Confirm the resulting pool is ONLINE with one RAIDZ1 vdev containing the
   four expected drives. Record its new pool GUID. Recreate datasets and
   shares from the saved configuration, then verify NFS access.
5. If a step reports a pool, disk or topology mismatch, stop. Do not accept a
   prompt to initialize or erase disks as a troubleshooting shortcut.

The new pool has a different GUID from the former pool. Update the recovery
inventory after deliberate replacement. A new empty pool does not restore
data. Restore data from backups before reconnecting normal clients.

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
