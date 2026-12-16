# Deepthot golden images and cloud init

The image contains the operating system and the small set of tools we always
want. The configuration drive tells a new machine who it is. Applications,
directory enrollment and service data belong in the machine's playbook, not in
the shared image.

This workflow starts with the distribution's cloud image, updates its packages,
installs the guest agent and Emacs, removes instance-specific state, and tests
real Proxmox clones. A template is ready only after those checks pass.

## Releases and image identities

| Distribution | Maintained release | Template ID | Template name |
| --- | --- | --- | --- |
| Ubuntu LTS | 26.04 | 1000 | deepthot-ubuntu-26-04 |
| Ubuntu LTS | 24.04 | 1001 | deepthot-ubuntu-24-04 |
| Rocky Linux | 10 | 1100 | deepthot-rocky-10 |
| Rocky Linux | 9 | 1101 | deepthot-rocky-9 |
| Debian stable | 13, trixie | 1200 | deepthot-debian-13 |

Ubuntu owns IDs 1000–1099, Rocky 1100–1199 and Debian 1200–1299.
The initial current release gets the first slot and its previous release the
next slot. Each release keeps its assigned ID permanently. New releases take
the first unused slot in their distribution's range; retired releases retain
their slot. IDs do not wrap or shift when a release becomes the previous one.
Point releases refresh the existing template.

At Joy's request, old templates 902, 911, 915, 931, 1001, 1100 and 1102
were removed after checking 58 existing VM file disks for backing dependencies. Existing machine creation
now defaults to deepthot-ubuntu-26-04 (Ubuntu 26.04 LTS, template 1000),
as requested by Joy on December 4. Explicit vm.template declarations can select
a different accepted release. Existing guests are not rebuilt.

Upstream release information: [Ubuntu](https://wiki.ubuntu.com/Releases),
[Rocky image formats](https://docs.rockylinux.org/teams/rel_eng/image/),
[Debian](https://www.debian.org/releases/).

## What belongs in the image

The common package list is qemu-guest-agent, emacs-nox, cloud-init,
openssh-server, sudo and python3. The last four provide initialization and
Ansible access. Ubuntu/Debian also use cloud-guest-utils; Rocky uses
cloud-utils-growpart. Rocky may resolve emacs-nox to the emacs-nw package; acceptance checks the
installed provider and runs emacs --batch. The executable is emacs.

The QEMU guest agent lets Proxmox discover addresses and run guest operations.
It is different from installing a full QEMU hypervisor inside every guest.

No application stacks, IPA enrollment, user passwords, controller private keys,
DHCP leases, previous SSH host keys or previous machine identity are baked in.
Extra packages can be added to images/catalog.json. Keep the baseline small.

## Resources and disk size

The target starting disk is 2 GiB for all five releases, accepted only after a
clone boots at that exact capacity and the separate growth test passes.
Upstream images are larger (Ubuntu Minimal 3.5 GiB, Debian 3 GiB and Rocky Base
10 GiB); those are temporary build sources rather than the desired VM minimum.
The builder copies files into new native filesystems on a smaller disk, keeps
all filesystem UUIDs and partition GUIDs. An upstream separate /boot remains
a separate filesystem at its original capacity; its files are never merged into
root. EFI filesystem bytes are copied intact. Root occupies the remaining
space after EFI and boot. If the requested disk cannot hold the separate
filesystems with the required headroom, the build fails; increase the per-image
target_disk_gib rather than removing the boot partition. Images without a
separate upstream /boot retain their existing mount layout.

Rocky templates retain the latest installed kernel and omit duplicate rescue
images. Emacs remains a required package, including its native-compilation
compiler dependencies. Package updates happen on the larger temporary source
before the final small image is assembled. Existing VM disks are never shrunk.

The published Ubuntu generation remains 4 GiB. Rocky 9 and 10 were accepted
and published at 2 GiB with the earlier merged-boot recipe. Those existing
artifacts are unchanged by the source correction: future builds preserve an
upstream separate /boot and may require a larger target_disk_gib. The worker
must receive the corrected source before another scheduled build is allowed.
Debian upstream already stores /boot within root, with a separate EFI filesystem;
the repacker preserves that layout rather than merging a boot filesystem.

The catalogue starts Ubuntu/Debian at one core and 512 MiB and Rocky at one core
and 1024 MiB; actual acceptance results determine whether those are viable.
Offline package preparation uses a separate 1536 MiB, two-vCPU appliance.

CPU and RAM can generally be reduced again with a guest shut down. Disk growth
is the difficult one-way choice: Proxmox disk enlargement does not safely imply
that the guest partition and filesystem have grown. Check all three layers:
virtual disk, partition or logical volume, and filesystem.

Rocky's Base cloud image is selected instead of its LVM variant to keep root
growth simple. Appliance minimums are separate; these numbers do not apply to
TrueNAS or Home Assistant.

## The configuration drive

For Linux, Proxmox normally generates a NoCloud seed drive. cloud-init discovers
a filesystem labeled cidata; the seed contains these standard files:

| File | Purpose |
| --- | --- |
| meta-data | instance-id and local-hostname; identifies this particular machine |
| user-data | #cloud-config settings, users, SSH keys, packages and commands |
| network-config | Interface addresses, DHCP, routes and DNS |
| vendor-data | Optional site or provider defaults |

These templates use UEFI (OVMF), q35 hardware, a virtio-SCSI root disk on
scsi0 and the initialization disk on scsi1. An IDE seed on this hardware was
detected too late in real boot testing. The seed drive slot and volume filename
are Proxmox details; cidata and its contents are the NoCloud convention.

The seed may be mounted temporarily during discovery; it need not remain
mounted at a familiar permanent directory. cloud-init caches instance data in
/var/lib/cloud. Do not confuse that cache with the authoritative seed drive.

The baked image retains the distribution's generic default identity until
initialization supplies another one. Proxmox's VM name normally becomes the
guest hostname. Merely changing a VM's display name after it has initialized
does not guarantee all once-per-instance initialization will rerun.

Source: [NoCloud datasource](https://docs.cloud-init.io/en/latest/reference/datasources/nocloud.html).

## Proxmox controls

These controls were checked against qm help set on the actual hypervisor.

| Proxmox setting | Meaning and Deepthot use |
| --- | --- |
| name | VM display name and input to generated guest hostname data |
| ciuser | Guest account to receive injected access; ansible for managed clones |
| sshkeys | Path to a public-key file on the Proxmox host, not key text |
| cipassword | Sets a guest password; leave unset and use SSH keys |
| ciupgrade | Default 1 for normal clones; vm.first_boot_updates: false sets 0. Acceptance clones explicitly use 0. |
| citype | nocloud for these Linux images; other providers and Windows differ |
| ipconfig0 | DHCP or static IPv4/IPv6 and gateways for net0 |
| ipconfigN | Configuration matching the corresponding additional virtual NIC |
| nameserver | DNS server addresses supplied to the guest |
| searchdomain | DNS search suffixes |
| cicustom | Override user, network, meta and/or vendor data with snippet volumes |
| ide2 / scsiN | Attach the storage:cloudinit seed volume on a suitable bus |
| agent | Enable the Proxmox side; the agent package must also run in the guest |
| serial0 / vga | Serial console configuration for a headless cloud image |
| scsihw / scsi0 | Disk controller and root disk attachment |
| cores / memory | Starting resources; independent of the disk's minimum capacity |
| cpu / machine / bios | CPU features, virtual hardware and firmware compatibility |
| boot | Root boot order; do not accidentally boot installation media |
| onboot / startup | Whether and when this VM starts with the hypervisor |

A custom user-data file replaces the generated user-data section. Include the
user, keys and other settings you still need; do not assume replacement merges
them automatically. Custom snippets must be on storage that supports snippets
and is available to any node that might run the VM.

Useful inspection commands:

```sh
qm cloudinit dump VMID user
qm cloudinit dump VMID meta
qm cloudinit dump VMID network
qm cloudinit pending VMID
qm cloudinit update VMID
```

Regenerating the drive changes the data available to the guest. It is not the
same as making cloud-init repeat every first-boot operation.

## cloud config controls

The table covers the controls relevant to our machines. Each tested image also
has a cloud-init-schema.txt captured from its installed version using
cloud-init schema --docs all where supported, or its installed JSON schema. Those version-specific references are the full
module option lists; a feature in today's online manual may be absent from an
older image.

| Area | Common keys | What to decide |
| --- | --- | --- |
| Identity | hostname, fqdn, preserve_hostname, prefer_fqdn_over_hostname, manage_etc_hosts | Short name versus FQDN and whether cloud-init may change it |
| Accounts | users, name, groups, shell, homedir, sudo, lock_passwd, expiredate | Bootstrap account and privilege policy |
| SSH access | ssh_authorized_keys, ssh_pwauth, disable_root, allow_public_ssh_keys | Who can log in and by what method |
| SSH host identity | ssh_deletekeys, ssh_genkeytypes, ssh_keys | Generate new host keys; never clone private host keys |
| Passwords | chpasswd, password, lock_passwd | Avoid cleartext or shared passwords in templates and seed data |
| Package work | package_update, package_upgrade, packages, package_reboot_if_required | Normal clones upgrade on first boot; the VM declaration can opt out |
| APT | apt sources, mirrors, primary/security, preserve_sources_list | Debian/Ubuntu repositories and signing configuration |
| RPM repositories | yum_repos and distro-supported package configuration | Rocky repositories, keys and package-manager differences |
| Partition growth | growpart mode, devices, ignore_growroot_disabled | Expand the root partition when the virtual disk is larger |
| Filesystem growth | resize_rootfs | Expand supported filesystems; LVM needs additional treatment |
| Extra disks | disk_setup, fs_setup, mounts | Partition, format and mount explicitly selected non-root disks |
| Swap | swap filename, size, maxsize | Optional swap; do not bake machine-specific allocations casually |
| Files | write_files path, content, permissions, owner, defer, append | Small bootstrap files, with correct ownership and timing |
| Commands | bootcmd, runcmd | Early every-boot commands versus later once-per-instance work |
| Time and locale | timezone, locale, keyboard, ntp | Guest time zone, locale and time synchronization |
| Proxy and trust | ca_certs, apt proxy and service-specific proxy controls | Trusted CA roots and package proxy configuration |
| Completion | final_message, phone_home, power_state | Reporting and shutdown/reboot behavior |
| Engine | datasource_list, datasource, cloud_init_modules, cloud_config_modules, cloud_final_modules | Data discovery and enabled initialization stages |

Network configuration has its own versioned schema rather than an ordinary
user-data network setting. Version 1 commonly describes physical interfaces and
subnets; version 2 describes ethernets, matches, DHCP, addresses, routes,
nameservers, bonds, bridges and VLANs. Renderer support varies. Proxmox normally
generates the network data, so do not duplicate competing configuration inside
the image.

Source: [cloud config reference](https://docs.cloud-init.io/en/latest/reference/cloud-config.html)
and the installed per-image schema references.

## When settings run

cloud-init has local, network, configuration and final stages. Module frequency
matters: some work is once per instance and some runs on every boot. runcmd
prepares commands for the final-stage script runner; bootcmd is earlier and
normally repeats. Network availability and user creation timing matter when
writing commands or files.

The instance-id is part of first-boot determination. Reusing cached state or
copied identifiers can cause initialization to be skipped. Changing metadata
is not a general configuration-management replacement; ongoing desired state
belongs in Ansible.

## Updating and cleaning

Packages are upgraded during the build, before the image is sealed. Build-time
repository failures are fatal. A stale package cache must not produce a false
report that nothing needs upgrading.

Build DNS is supplied explicitly because a host's loopback DNS stub may not
work from the libguestfs appliance. The original guest resolver configuration
is restored afterward; the build resolver is not baked into every clone.

Before templating, the builder clears cloud-init logs, cache/seed state and
machine ID with cloud-init clean. It then explicitly leaves a regular
/etc/machine-id file containing uninitialized, so systemd creates a fresh ID
before networkd needs DHCP. It removes SSH host keys and old leases, clears
package caches and logs, and compacts the QCOW2 image. The template stays
powered off. Each clone then creates its own identity and host keys.

Normal VMs upgrade packages on first boot by default, even when the source image
is current. Set the VM declaration's switch to false to disable that upgrade:

```yaml
vm:
  name: example
  id: 8316
  ip: 192.168.42.250
  first_boot_updates: false
```

Omitting first_boot_updates enables the upgrade. This controls Proxmox ciupgrade
and therefore cloud-init's once-per-instance package upgrade. The base role waits
for cloud-init before installing packages, so it does not race first-boot APT.
Changing the flag on an already initialized guest changes its seed settings; it
does not rerun first-boot modules or immediately upgrade that running guest.

The sealed image keeps package_update and package_upgrade false as fallback
values. Proxmox emits package_upgrade: true when ciupgrade is enabled, overriding
the fallback; when disabled it omits that setting, allowing the false fallback
to make the opt-out work. cloud-init refreshes package metadata when performing
an upgrade. Custom user-data can override this policy and must be reviewed if
cicustom is used.

Image acceptance clones explicitly set ciupgrade to 0 so tests measure the
prepared artifact rather than repair it at first boot. They independently check
for pending upgrades. The separate vm.update_packages switch still defaults
false: set it true to request an Ansible package upgrade on playbook runs,
including existing guests. Package installation and repository-cache refreshes
can still occur with first_boot_updates false; installing selected packages is
not the same as upgrading every installed package. Distribution background
security-update services are not disabled by this switch.

Reference: [cloud-init clean](https://docs.cloud-init.io/en/latest/reference/cli.html).

## Distribution differences

| Distribution | Image and configuration differences |
| --- | --- |
| Ubuntu | Use released LTS server cloud images, not daily/development or desktop images. APT, distro cloud-init defaults and netplan/systemd networking apply. Match CPU architecture variants deliberately. |
| Debian | Use genericcloud for this virtual hardware, not the separately named nocloud image that may have different initialization assumptions. APT, default user, image kernel and network renderer differ from Ubuntu. |
| Rocky | Use released GenericCloud Base, not EC2, Azure or LVM by accident. DNF/RPM and SELinux apply. Rocky 10 CPU feature requirements must match the physical host. |
| HAOS and TrueNAS | Vendor appliances have their own initialization, upgrades and recovery. Do not inject generic Linux packages or assume NoCloud support. Treat imported disk, hypervisor hardware and vendor configuration as separate managed layers. |

## Monthly refresh and retirement

The schedule is the first Sunday at 03:00 America/Phoenix. A server-side
job avoids depending on the laptop being awake. Only one build/test sequence
runs at a time, and failures stop promotion.

The monthly job discovers released LTS/major versions from Ubuntu's official
meta-release-lts feed, Rocky's official release directories and Debian's stable
Release metadata. It maintains two Ubuntu LTS releases, two Rocky majors and
one Debian stable. It creates a proposed catalogue, builds and tests candidates,
and commits the new active/retired catalogue only after the entire selected run
passes. A failed run leaves the accepted catalogue unchanged.

Retired entries keep their last accepted artifact and template. Explicit
--image RELEASE --regenerate-retired permits a deliberate security rebuild.
Frozen does not mean still security-current. A new Rocky major requires a
verified signing_fingerprint added to images/catalog.json before it can build;
unknown signing keys stop the job. IDs do not wrap or reuse retired identities.

Ubuntu checksum signatures use the installed Ubuntu cloud-image keyring. Rocky
checksum signatures use pinned distribution signing-key fingerprints. Debian's
cloud directory supplies SHA512SUMS over official HTTPS but no signature there;
this workflow records that weaker verification honestly.

Refresh means replacing the prepared artifact and accepted template generation,
not upgrading existing VMs. Full clones retain their own disks.

## Acceptance

For every release, use a disposable clone with a larger disk than the template.
Verify cloud-init completion, supplied hostname, DHCP/network access, injected
SSH key and sudo, installed agent/editor/management packages, running guest
agent and root filesystem growth. Query fresh package metadata and record
remaining updates.

Then enlarge the running clone's disk again, grow its partition and filesystem,
and verify additional usable space. Boot another clone and compare machine ID
and SSH host key against the first. They must differ.

Capture the actual cloud-init reference from each release. Retain failures for
inspection; clean up only test VMs positively owned by this workflow. Record
per-release results in acceptance.json and build provenance in manifest.json.
A source download or successful offline customization alone is not acceptance.

## Commands

Run commands through the project logger. State and images belong outside Git
on persistent storage; the source repository contains code and catalogue only.

```sh
python3 scripts/golden_images.py plan --state /persistent/image-state
python3 scripts/golden_refresh.py --state /persistent/image-state --discover
python3 scripts/golden_refresh.py --state /persistent/image-state --resume
python3 scripts/golden_refresh.py --state /persistent/image-state --image ubuntu-24-04
python3 scripts/golden_refresh.py --state /persistent/image-state --image ubuntu-24-04 --regenerate-retired
```

Use --resume after inspecting a stopped run. Remove only positively owned failed
test guests before retrying; an occupied ID is never assumed disposable. The
retired-release example applies once that known release has become inactive.
The deployment and refresh-promotion implementation must pass actual worker
acceptance before the timer is enabled.

## Bootstrap access and worker ownership

Proxmox templates use the ansible account, public-key authentication and the
site's bootstrap public keys in root-owned /etc/deepthot-images/bootstrap.pub.
The initial commissioning adopted only public keys from old template 1102;
that template is no longer an ongoing dependency. For a new installation, set
DEEPTHOT_IMAGE_BOOTSTRAP_KEY_FILE to a local public-key file. The playbook refuses
to proceed without an existing or explicitly supplied key file. Use the same
setting to rotate approved keys. No private key or password is embedded in an
image. Clone-specific sshkeys can override the inherited set.

The worker runs as imagebuilder on Eddie with KVM access, two CPU cores worth
of build capacity, a 4 GiB memory cap and private state in
/var/lib/deepthot-images. Root-owned source lives in /opt/deepthot-images. A
root helper makes the installed kernel readable for libguestfs without changing
/boot permissions; its version selects matching modules. The worker-local
network selector uses libguestfs SLIRP networking because passt selected the
wrong network on the multi-interface controller. This changes no host routes.

A dedicated worker SSH key can reach only the restricted publisher on Heart of
Gold, from Eddie's address. It cannot open an administrator shell. The endpoint
permits catalogue image uploads, owned candidate/template operations and bounded
disposable tests. The publisher host key is pinned through the existing trusted
administrator connection. Only one golden test guest runs at a time.

Candidate templates use canonical ID + 200000. Test A uses + 80000 and test B
uses + 180000. Ownership markers and release keys are checked before changes.
The canonical ID changes only after both clones pass; existing full clones keep
their disks. One prior root disk is retained during refresh and the older one
is removed on the next successful replacement. Build failure leaves the prior
canonical generation available. Failed test guests remain for inspection and
must be explicitly removed before retrying; ordinary resume never destroys an
unexpected VM occupying an ID.

The timer is intentionally disabled during commissioning. The accepted worker
run and final deployment state are recorded separately in the worklog/results.
Use systemctl status deepthot-golden-images.service and journalctl -u
 deepthot-golden-images.service on Eddie to inspect execution. Worker stdout and stderr go to the systemd journal.

## Filesystem UUID policy

Persistent mounts use filesystem UUIDs. The builder converts upstream LABEL,
PARTLABEL, PARTUUID or device-path entries in fstab to the filesystem's UUID.
Offline root growth discovers the operating system, reads its UUID, then
resolves the device required by the partition tool. Live growth resolves the
mounted root UUID in the same way. Device names are temporary tool inputs,
never the saved identity. Acceptance verifies UUID-based mounts and an unchanged
root filesystem UUID after expansion.

Full disk clones preserve filesystem UUIDs, which is useful for consistent boot
references inside each separate VM. They must not be attached together to one
operating system with duplicate identifiers. Moving a cloned filesystem between
guests preserves its identity; converting LVM layouts is a separate operation
and is not performed by this builder.

## What the older machines tell us

The live inventory contained 36 non-template VMs when inspected. Existing
Linux templates include 1102 deepthot-24-04, 1001 ubuntu-cloud and the older
902 Debian 12, 911 Ubuntu 22.04, 915 Ubuntu 24.04 and 931 Rocky 9 templates.
Template 1100 showed zero disk capacity in the VM summary, while its detailed
configuration later showed a 3 GiB disk; its usability was not established. The
old resources are not mapped to new releases by guessing from their numbers.

The old /root/getimages.sh on Heart of Gold and the legacy configuration
repository's image/template scripts downloaded distribution cloud images and
imported them into Proxmox. They evolved per image and contain stale releases,
inconsistent error checking and destructive replacement before successful
acceptance. They must not be run as the new monthly workflow. The replacement
builds a separate candidate and tests it before touching the canonical template.

HAOS VM 312 has a recorded import of haos_ova-16.0.qcow2. TrueNAS VM 310 has an
associated TrueNAS SCALE 24.04.0 ISO and controller passthrough, but the ISO alone
does not prove its original installation path. Their future adoption should
record source version/checksum, virtual hardware, passthrough, storage ownership,
backup/restore and vendor-supported configuration. Generic package injection
into either appliance is outside this Linux-image workflow. Neither appliance
was changed during this work.

## Compatibility observed during commissioning

This Proxmox version generates cloud-init's older string `user` field. Recent
cloud-init records a deprecation warning and says it will be removed in 27.2.
Acceptance records that warning while requiring no actual initialization errors;
other recoverable errors fail acceptance. Before a cloud-init release removes
this field, update Proxmox's generator or provide supported custom user data
with a users list. Do not suppress all cloud-init warnings to work around it.

The worker's temporary build resolver uses the catalogue DNS server explicitly.
Its original resolver is restored before sealing. Eddie's older libguestfs
could not resolve names through the inherited SLIRP DNS address in its first
commissioning run; strict metadata refresh stopped the build rather than
reporting stale packages as current.

Eddie's appliance networking also requires isc-dhcp-client explicitly. The
minimal tool installation omitted it even though libguestfs lists it in its
appliance package set. A read-only appliance showed eth0 present but without an
address or route. Installing dhcpcd-base alone does not satisfy that older
appliance initialization path. The role now declares the required package.

The restricted publisher keeps a persistent release-to-ID registry so future
release discovery cannot reuse an occupied or retired slot for another release.
Proxmox operations require numeric VMIDs; these API identifiers are separate
from the filesystem and hardware UUID policy.

## Watching Eddie work

The image worker sends its output to the systemd journal. Follow the build with:

```sh
ssh -t eddie 'sudo journalctl -u deepthot-golden-images.service -n 50 -f'
```

The output includes preparation stages, candidate publication and real clone
checks. Package operations may be quiet until the underlying tool completes.
The build work is a script running on Eddie; local model reviews are separate
evidence and their responses are checked independently.

## Rocky SELinux mode

Joy selected permissive mode for the Rocky baseline. Denials are logged and do
not block operation. The catalogue setting rocky_selinux_mode supplies the
default; an individual image can override it with selinux_mode. Supported values
are permissive, enforcing and disabled. The build configures both SELINUX in
/etc/selinux/config and the early kernel command line, and acceptance checks the
actual running mode. No policy exceptions are generated automatically.

RPM kernel updates performed inside an offline appliance can inherit that
appliance's kernel arguments. The finalizer replaces those with explicit VM
arguments, uses the root filesystem UUID, and regenerates a generic dracut image.
This prevents the build appliance's root UUID and boot flags from reaching the
new VM.

## Future projects

Deferred work is tracked in the [Mostly Harmless roadmap](https://github.com/users/denebeim/projects/2):

- [Evaluate mkosi](https://github.com/denebeim/mostly-harmless/issues/56).
- [Design per-project release bundles and update repositories](https://github.com/denebeim/mostly-harmless/issues/57).
- [Restore menu-driven network installation](https://github.com/denebeim/mostly-harmless/issues/58).
- [Commission unattended refresh on Eddie](https://github.com/denebeim/mostly-harmless/issues/61).
- [Validate the corrected Rocky boot layout](https://github.com/denebeim/mostly-harmless/issues/62).
- [Verify bootstrap access and document key rotation](https://github.com/denebeim/mostly-harmless/issues/63).

Read each item's status and prerequisites before starting. Listing work does not
authorize a deployment or reverse an existing decision. The
[D004](https://github.com/denebeim/mostly-harmless/blob/423c39f6b3e384469cd9df6a6e6a9eaa502ec012/docs/decisions.md#d004--upgrade-normal-vms-on-first-boot-with-an-opt-out)
and [D005](https://github.com/denebeim/mostly-harmless/blob/423c39f6b3e384469cd9df6a6e6a9eaa502ec012/docs/decisions.md#d005--keep-monthly-image-refresh-separate-from-release-bundle-ideas)
preserve the choices behind the current recipe in the immutable
[work-log decision snapshot](https://github.com/denebeim/mostly-harmless/blob/423c39f6b3e384469cd9df6a6e6a9eaa502ec012/docs/decisions.md).

## Debian commissioning — December 4, 2026

Debian 13 passed real Proxmox clone acceptance with a 2 GiB starting disk and
512 MiB RAM. The first clone passed cloud-init, injected SSH/sudo access, required
packages and guest-agent checks, with no pending package upgrades. Its root
filesystem grew at first boot on a larger disk and again after online disk
enlargement, retaining the root filesystem UUID. The second clone booted at
exactly 2 GiB and had distinct machine, virtual hardware and SSH host identities,
while retaining the site's bootstrap public keys. Both disposable clones were
removed after their checks. Canonical template ID is 1200.

Prepared artifact SHA256:
`a62e2342323c6f0d307fcaa46c7deb9e2b49e182308dd0c8c6b83638f89d7d65`.
The upstream checksum was verified over official HTTPS; Debian's cloud directory
did not provide a signed manifest. Build and acceptance records remain in the
private persistent image-state directory alongside the package inventory and
installed cloud-init schema. This is a tested recipe with provenance, not a
bit-for-bit reproducible build: upstream latest URLs and package repositories
can change.

All 38 repository unit tests passed in the project virtual environment. The
golden_images.yaml syntax check passed with the installed project collections.
The corrected separate-/boot Rocky path has regression coverage but has not
been built or boot-tested; the owner requested no Rocky rebuild. Eddie's worker
was not redeployed or enabled during this Debian commissioning.

## Review fixes and interrupted runs

Downloads and release metadata restrict both initial URLs and redirects to HTTPS.
Worker installation requires a nonempty Ubuntu cloud-image signing keyring from
ubuntu-keyring before configuring the timer. The worker public key must be a
single unadorned Ed25519 key; only its algorithm and key bytes are placed on the
forced-command line, with a fixed comment.

A refresh stages and accepts the entire selected set before beginning promotion.
refresh-run.json retains the exact catalogue, selection and staged releases, and
proposed-catalog.json retains discovery proposals until the run succeeds. Use
--resume for interrupted runs; a fresh run refuses to overwrite the run journal.
A build or acceptance failure publishes none of that run's staged candidates.
Promotion consists of separate Proxmox operations rather than a cluster-wide
atomic transaction; a transport failure during promotion requires inspection
and resume. Matching already-promoted generations are recognized without
importing another disk.

Existing candidates are verified against their ownership, template state and
artifact checksum before reuse. Pending updates reject acceptance and trigger
a rebuild on resume. Failed disposable guests remain available for inspection
unless the workflow explicitly removes them after a known result; an occupied
test slot still requires inspection before retrying. Clone ownership is set in
the clone command so a later setup failure cannot leave a misidentified VM.

The previous fallback disk is retained until replacement succeeds. Rollback
restores the current disk and removes only newly imported volumes, never disks
present before the attempt. Successful replacement records retirement cleanup
in template metadata so interrupted cleanup can be retried. Publisher SSH calls,
uploads and Proxmox commands have bounded timeouts; a timeout can leave a remote
operation in progress, so inspect its state before resuming.

The review's subprocess warnings were audited individually: local programs use
argument lists with shell=False. Guest commands use a deliberately selected
remote shell with the complete command quoted as one argument; publisher JSON
is quoted on the administrator transport and sent over stdin on the restricted
worker transport. Publisher hostnames and test LAN addresses are validated.
Applying shell escaping to every argv element would corrupt arguments rather
than improve these boundaries. The registry-test recursion warning did not
reproduce; its local Path constructor was already independent of the mocked
module constructor, and that independence is now explicit as RealPath.
