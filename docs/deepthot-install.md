# Deepthot 1.0 installation guide

![The Deepthot lounge, with a mug waiting for you](../ai-twiddles/www/images/02-minimalist-lounge-labeled-mug.webp)

*Draft for release review. The complete production bring-up still needs a clean-checkout walkthrough.*

## Architectural decision context

This guide's relevant decisions are D004 (first-boot package upgrades), D008
(the default operating-system release for new VMs), and D009 (Deepthot address
allocation). Their immutable source for this review is the
[work-log decision record at `423c39f6b3e384469cd9df6a6e6a9eaa502ec012`](https://github.com/denebeim/mostly-harmless/blob/423c39f6b3e384469cd9df6a6e6a9eaa502ec012/docs/decisions.md). D010 through D012 were
accepted after the Deepthot 1.0 release-candidate work and are not represented
as decisions made for that earlier release. The guide remains a draft and does
not yet name a published release revision. Before publication, record the
release's exact Git revision and confirm which decision IDs applied to that
revision.

Pull up a chair. I wanted a little corner of the internet I could run myself.
Then I wanted to be able to put it back together after something ate the
disks. That's how you get from a mug of tea to a repository full of Ansible.

You can start here if Proxmox is already running and you can sign in to it.
We're going to set up the computer that runs Ansible, bring up the four foundation hosts, and log in on two different machines
and find the same files. Then we're going to restore a backup and actually boot it.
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

## Before the first VM

Use the published release revision and keep your inventory and credentials
in private files. Record the VM IDs, static addresses, DNS zones, storage
identities and management access for each foundation host. Start with
storage that Proxmox can reach while TrueNAS is offline. Keep the TrueNAS
boot disk and the services needed to start it on independent backing.

For changes to machines already serving users, use the
[existing-machine rollout plan](https://github.com/denebeim/mostly-harmless/pull/71).
Verify independent backups and a pre-change snapshot before applying an
approved change. Work one machine at a time.

## 1. Services — DNS, DHCP and Authentik

Give Services a static address. Bring up BIND first so the controller and
the IPA installer can resolve the names they need. Check forward and reverse
answers from both before installing IPA. Where BIND needs IPA discovery
records, set `bind9_import_ipa_discovery: false` for this first pass.

Use [services.yaml](../services.yaml) to review the BIND, Kea and Authentik
configuration. Supply the intended host records, listener, DHCP scopes
and private DDNS key. The checked-in DNS defaults use loopback port 5353
behind the existing DNS frontend, and BIND and Kea activation is tied to
Pi-hole cutover flags. Confirm which process will own port 53 and which
server will answer DHCP on each segment. The standalone activation commands
for a fresh installation still need verification. During an approved
cutover, verify a test lease and its forward and reverse DDNS records.

Authentik serves application sign-in. Enable `authentik_manage` with the
intended image, private database and application secrets, and its HTTPS
endpoint. Verify that the endpoint loads and a test user can sign in to an
application configured to use it. If your Authentik configuration uses IPA
as an identity source, finish that integration after IPA is healthy.

## 2. FreeIPA — host authentication and autofs

Bring up the IPA server with a stable hostname, correct DNS and synchronized
time. Verify the intended realm with a Kerberos login and identity lookup
before enrolling clients. Use [ipa_policy.yaml](../ipa_policy.yaml) to review
the supported users, groups, access rules and automount maps. Verify an
enrolled client resolves the expected numeric UID and GID and sees the
expected autofs map. Check that the map names the intended home export.

Return to Services if it needs IPA discovery records or an IPA-backed
Authentik source. For the BIND import, the controller needs the IPA CLI,
reachability to the intended realm and a valid Kerberos ticket. Query the
LDAP and Kerberos SRV records from the intended client network. For
Authentik, verify application sign-in with an account from the configured
source.

## 3. TrueNAS — block storage for Proxmox

Install TrueNAS on independent backing and verify the appliance, pool and
disk identities before provisioning storage. Present the VM block storage
only to the intended Proxmox initiators. Check that Proxmox sees the
intended device and capacity. Put a disposable VM disk there, write a
marker inside the guest, and confirm it survives a stop and restart.

Where TrueNAS also serves the NFS export named in the IPA automount map,
keep it separate from VM block storage. Sign in on Ubuntu and Rocky with
the same IPA user and confirm both clients see the same home files and
numeric ownership. Verify that a second user cannot read or write the
first user's private files.

## 4. Proxmox Backup Server — backup and restore

Install PBS and mount its designated backup disk before configuring the
datastore. Check device identity, mount and free space before applying a
datastore plan. Add PBS to Proxmox with a dedicated, datastore-scoped
backup token and keep the secret in private configuration.

Back up a disposable VM, verify the backup in PBS, and restore to a
different unused VM ID. Check the restored guest's network identity before
booting it, then compare a known file with the original. Verify home-data
recovery separately, including contents, ownership and access. Keep private
profiles, keys, and supported native configuration exports somewhere you
can reach while the foundation is down.

## Verify the bring-up

From a client, obtain a DHCP lease where DHCP is intended, resolve the
service names, sign in through Authentik, and log in to an IPA-enrolled host
with the expected home mounted. In Proxmox, verify the TrueNAS-backed disk
and boot the PBS restore. Record the revision, settings checked, and results
for each host. Before calling the guide finished, repeat these steps from a
clean checkout of the release revision.

The [playbook index](../README.md) lists the repository entrypoints.

## TODO for a later release

Turn this guide into a step-by-step walkthrough. Provide example configuration
files with labeled sections that explain the required settings and what to
replace. Define the options and secrets before the first command that needs
them. Put secrets in a private, untracked `.envrc`, using entries such as
`export secretname=foo` with placeholder values, and reference them in Bash
examples as `"$secretname"`.

Follow each step's prose with a copy-pasteable Bash block that produces the
state just described. Verify the blocks in order from a clean checkout.
