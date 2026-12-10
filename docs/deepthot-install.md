# Deepthot 1.0 installation guide

![The Deepthot lounge, with a mug waiting for you](../ai-twiddles/www/images/02-minimalist-lounge-labeled-mug.webp)

*Draft for release review. The integrated Magrathea evidence covers IPA,
TrueNAS and PBS. The Services-first walkthrough still needs a clean run.*

Pull up a chair. I wanted a little corner of the internet I could run myself.
Then I wanted to be able to put it back together after something ate the
disks. That's how you get from a mug of tea to a repository full of Ansible.

You can start here if Proxmox is already running and you can sign in to it.
We're going to set up the computer that runs Ansible, give it somewhere safe
to build, and get as far as logging in on two different machines and finding
the same files. Then we're going to restore a backup and actually boot it.
A successful backup job is lovely. I'd still like to see my files.

## Clone the repository

Use a Linux machine you trust as the **controller**. This is where you type
the commands. Proxmox is where the virtual machines run. You'll need Git,
Python 3 with its virtual environment support, SSH, and access to the
package and installation media sources for the operating systems you choose.

```bash
git clone https://github.com/denebeim/mostly-harmless.git
cd mostly-harmless
python3 -m venv .venv
.venv/bin/pip install -r requirements-controller.lock.txt
.venv/bin/ansible-galaxy role install -r roles/requirements.yml -p roles/galaxy_roles
.venv/bin/ansible-galaxy collection install -r collections/requirements.yml -p collections
.venv/bin/ansible-playbook --version
```

For the eventual release, check out the published 1.0 revision before
installing its dependencies. The version command should show the Ansible
copy in this checkout's virtual environment. Leave the controller's
[operating guide](../CONTROLLER.md) handy.

## Give your lab a place to live

My Proxmox host is Heart of Gold. The practice network is Magrathea.
Use whatever names make you happy. The machine names, disk IDs and addresses
in examples are placeholders. Use your own values in private files.

| Bring this with you | What it's for |
| --- | --- |
| A Proxmox node, a dedicated lab bridge, and unused VM IDs | Give the lab its own segment and keep the test machines easy to identify. |
| A lab subnet, static addresses and a management path | Reach the machines from the controller. Give installation traffic only the access you intend. |
| Bootstrap storage that works before the new NAS starts | Keep TrueNAS's own boot and data disks reachable even when TrueNAS is off. |
| Verified operating-system images and appliance installers | Bootstrap the Linux guests and install TrueNAS and PBS from their vendor media. |
| Private credentials and trusted SSH/TLS identities | Let the controller verify each target before it configures anything. |

Use synthetic users and files in this lab. Check that it can't use production
shares or DNS and that you haven't picked an address from a live subnet.
Write down which device backs each datastore before creating anything.

```mermaid
flowchart LR
    A["Ansible controller"] --> B["Proxmox and independent bootstrap storage"]
    B --> S["Services and bootstrap DNS"]
    S --> C["FreeIPA and lab DNS"]
    B --> D["TrueNAS and home datasets"]
    B --> E["PBS and a dedicated backup disk"]
    C --> F["Ubuntu and Rocky clients"]
    D --> F
    E --> G["Disposable restore VM"]
```

## Start with one disposable Linux guest

Pick a supported image and prepare a Proxmox cloud-init template. The
[golden image guide](golden-images.md) covers the repository's image catalogue
and refresh workflow. Image artifacts and the refresh state live outside Git.
If you're using an existing template, verify the guest can start, take its
cloud-init config and answer SSH before relying on it.

Start with a private VM declaration for a new ID and address. Follow
the [controller guide](../CONTROLLER.md#setup-and-run) for the required
variables and host-key workflow. Use the standalone `create_vm.yaml` entrypoint
for a guest without optional services. Check its address and SSH, then confirm
Proxmox reports the guest agent online. This gets the boring bits out of the
way before a directory server or NAS is involved. I like boring here.

## Bring up the foundation

The install order is **Services → FreeIPA → TrueNAS → PBS**. If Services
needs records from the IPA realm, bring up bootstrap DNS first and come
back to finish Services once IPA is answering. Keep the isolated lab on
static addresses and point enrolled lab clients at IPA for their realm.

### Services first

Build the Services VM on independent bootstrap storage and give it a
static address. Services is the home for BIND and Kea. For the first pass,
you need working DNS where the IPA installer runs. Verify the intended
resolver is reachable and answers the parent forward-zone SOA and reverse
DNS lookups. Let IPA create its own lab zones during installation.

Use `services.yaml` as the reference for BIND, Kea and DDNS. It currently
contains Deepthot-specific VM and LAN settings, reads host records from
the BIND role’s `hosts.csv`, and defaults BIND to loopback port 5353 behind
the existing DNS frontend. Its service activation paths are tied to the
Pi-hole cutover flags. A fresh Services setup needs its own VM, DNS zone,
resolver, listener, DHCP scope and private DDNS key settings. The standalone
activation commands still need a clean-install walkthrough. Until then, an
existing lab-approved resolver can supply bootstrap DNS for the IPA test.
Leave Kea off on the static-only lab segment.
[Services playbook](../services.yaml)

### IPA, TrueNAS and PBS

1. **FreeIPA** gives the lab its accounts and DNS. Bootstrap the Rocky Linux
   server first using `magrathea_ipa.yaml`. Verify the IPA health checks,
   forward and reverse DNS, and a Kerberos login against the lab realm.
   Use `ipa_policy.yaml` for the synthetic users, groups and automount maps.
   Plan the policy first and check that a repeat run proposes no changes.
   [IPA bootstrap](https://github.com/denebeim/mostly-harmless/pull/69) ·
   [IPA policy](https://github.com/denebeim/mostly-harmless/pull/75)

   **Finish Services here if it needs IPA discovery.** On the bootstrap pass,
   leave the Services VM unenrolled and set `bind9_import_ipa_discovery: false`.
   Once IPA is healthy, enable the import only if BIND serves a zone that
   needs those discovery records. The controller needs the IPA CLI, access
   to the intended realm and a valid Kerberos ticket. Verify the LDAP and
   Kerberos SRV answers from the intended client network. Where Services
   provides DHCP on a separate segment, verify a test lease and its forward
   and reverse DDNS records there.

2. **TrueNAS** serves the home directories and a separate disposable iSCSI
   test disk. Install the appliance on independent backing, then use
   `truenas_storage.yaml` with the private lab profile. Check the pool and
   both services. Set home permissions with the numeric IDs issued by IPA.
   The NFS policy playbook is available for capturing and planning a
   reproduction of NFS settings. Retarget any client restrictions and
   identity mappings before using the policy in a different lab.
   [Storage playbook](https://github.com/denebeim/mostly-harmless/pull/67) ·
   [NFS policy](https://github.com/denebeim/mostly-harmless/pull/79)
3. **Proxmox Backup Server** holds the backup of your test guest. Install
   PBS, prepare its separate data disk, and mount it before running
   `pbs_service.yaml`. Start in plan mode and check the mount, device identity
   and available space. Use a dedicated backup token scoped to the datastore
   and keep its secret in your private configuration.
   [PBS playbook and recovery test](https://github.com/denebeim/mostly-harmless/pull/68)

Now enroll a disposable Ubuntu client and a disposable Rocky client. Sign in
as each test user on both. Make a file on one machine and read it from the
other. Check that the numeric user and group IDs agree, and that neither
user can read the other's private files. Replace one client and repeat the
test. If you only test as root, you'll miss most of the interesting part.

## Put it back together

Back up a disposable VM, verify it on PBS, and restore it to a different
unused VM ID. Before you boot it, check its MAC and address. Inside the
restored guest, compare a known file with the original. Keep the restored
archive's `vzdump-qemu-` filename so Proxmox can recognize it.

Test restoring home data into a separate dataset, including the file
contents, ownership and access rules. Also keep your private profiles, keys
and each appliance's supported configuration export someplace you can get
to when the lab is down. Those are inputs to recovery.

The [integrated acceptance matrix](https://github.com/denebeim/mostly-harmless/pull/70)
lists the finished-system checks. The
[release evidence](https://github.com/denebeim/mostly-harmless/blob/1b9cd41/docs/bootstrap-lab/acceptance.md#magrathea-release-evidence)
records what passed during the Magrathea run. A working lab is your point of comparison
for any existing machine. The
[existing-machine rollout plan](https://github.com/denebeim/mostly-harmless/pull/71)
covers adoption, backups and rollback separately.

## Where this meets the rest of Deepthot

The [playbook index](../README.md) lists other pieces from my setup. Eddie's local AI stack and the
[Deepthot landing page](../ai-twiddles/www/README.md) have their own install
paths and dependencies. The landing page needs a Docker host, an existing
Traefik proxy network and a trusted certificate for the site name.

By the end of the lab checks, you'll know how to get a new guest onto the
network, log in and pick up your home directory from another machine, and
recover a guest from backup. That's the part I want to be able to do again
when I need it.