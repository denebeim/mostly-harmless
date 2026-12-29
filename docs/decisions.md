# Mostly Harmless decisions

Short architecture decision records preserve the context behind choices. This
is a record of decisions, not a future-work list; use the
[roadmap](https://github.com/users/denebeim/projects/2) for work and priorities.
The original entries were recorded on December 4, 2026. Earlier choices are identified
as historical rather than assigned an invented decision date.

When a decision changes, keep the old record, mark it Superseded and link the
replacement. Before acting on a conflicting request, show Joy the earlier
choice and its reason. An explicit informed reversal does not need another
round of permission.

## D001 — Keep future work in GitHub Projects

Status: Accepted. Decision owner: Joy.

Context: Deferred tasks were buried in the golden-image guide, and multiple
assistants need a common place to find them. Joy confirmed GitHub Projects,
rather than Google's similarly named tools.

Decision: Use the Mostly Harmless roadmap, with linked issues for concrete work.
Horizon distinguishes Now, Next, Later, Parked and Needs decision; Status tracks
execution. Do not invent delivery dates. Keep source guides focused on current
behavior and link to the work items.

Consequence: Reprioritization happens in the project; issue descriptions retain
requirements and acceptance criteria. Project membership alone authorizes no
implementation, allocation or deployment.

## D002 — Preserve an upstream separate boot filesystem

Status: Accepted. Decision owner: Joy.

Context: The earlier two-GiB Rocky recipe merged /boot into root to save disk
space and avoid fixed boot-partition headroom. Joy wants the independent boot
filesystem retained for boot and future root-storage flexibility.

Decision: Preserve upstream /boot as a separate filesystem, its capacity,
filesystem UUID and partition GUID. If a target is too small, fail instead of
merging it. Preserve an upstream root-plus-EFI layout where there is no separate
boot filesystem; adding one is a separate layout decision.

Consequence: A future Rocky image may need a larger target. Published merged-boot
Rocky artifacts remain historical results, not evidence that the corrected
layout passed boot acceptance. Do not rebuild them without authorization.

## D003 — Avoid upgrades on every first boot

Status: Superseded by [D004](#d004--upgrade-normal-vms-on-first-boot-with-an-opt-out).
Historical choice recorded in the December 3 golden-image planning checkpoint.

Context: Images were updated during preparation, and acceptance needed to test
the sealed artifact without fixing it during boot.

Decision at that time: Disable forced first-boot package upgrades.

Consequence: Normal clones could start with packages older than the current
repositories. Joy explicitly revisited this tradeoff on December 4.

## D004 — Upgrade normal VMs on first boot, with an opt-out

Status: Accepted. Supersedes D003. Decision owner: Joy.

Context: Joy prefers applying available updates even to a recently built image;
normal provisioning often needs repository access for package installation.

Decision: vm.first_boot_updates defaults true. false disables cloud-init's
first-boot upgrade. Keep vm.update_packages as the separate default-false
Ansible-run option. Image acceptance clones still explicitly disable upgrades
and independently check package currency.

Consequence: Normal first boot needs working repositories and may take longer.
Opt-out is available for offline or controlled builds. Package installation is
not a guarantee that all installed packages get upgraded. Image fallback values
remain false because the installed Proxmox generator omits package_upgrade when
ciupgrade is disabled; normal VM user-data enables the upgrade.

## D005 — Keep monthly image refresh separate from release-bundle ideas

Status: Accepted. Decision owner: Joy; confirmed in the December 4 worklog.

Context: Joy described an earlier quarterly delivery process while discussing
future per-project image/profile/repository bundles.

Decision: Deepthot image refresh remains monthly, first Sunday at 03:00
America/Phoenix. The quarterly example is design history, not a schedule change.
Mkosi evaluation and release packaging are parked in the roadmap, not adopted.

Consequence: A future packaging discussion does not silently alter the worker
schedule or enable the currently disabled timer. Worker commissioning and
schedule enablement remain separate outstanding work.

## D006 — Treat the Ollama LAN-access proposal as an unresolved reversal

Status: Current configuration recorded; replacement decision needed.

Context: CONTROLLER.md intentionally keeps Eddie's Ollama API reachable from the
trusted LAN. [Issue #14](https://github.com/denebeim/mostly-harmless/issues/14)
proposes Docker-only reachability and removal of the LAN listener.

Decision: Do not infer that listing the older issue in the roadmap approves
removing LAN access. Mark it Needs decision and reconcile the intended clients
and access policy with Joy before implementation.

Consequence: Existing service access remains as configured; neither issue age
nor roadmap priority silently overrides the owning configuration and current
requirements.

Clarification (December 5, 2026): Keep a model available through Deepthot's
intended client-facing access path, regardless of where Ollama runs. Public
or remote access, if approved, goes through the authenticated front end
(such as LibreChat), not directly to the unauthenticated Ollama API. Do not
publish or forward the raw Ollama port to the internet.

For the Docker migration in #14, the target is an internal Docker network
reachable only by approved stack services, with no host/LAN port published
for the raw API. Inventory existing LAN consumers and agree on how each
authorized client will reach the model before removing its current path.
This clarifies the target boundary, not current state or authorization to
change the listener. Push back on changes that would drop Deepthot's model
availability or bypass its access controls.


## D007 — Use the systemd journal for the deployed image worker

Status: Accepted. Decision owner: Joy.

Context: The image playbook installed a separate session-log wrapper, log file
and reader ACLs. Joy requested removal of that setup from future deployments
while leaving installed files and running systems alone.

Decision: The image role does not install the session-log helper, create or
manage a worker log file, manage reader ACLs or grant write access to the code
directory for logging. The worker runs golden_refresh.py directly and sends
stdout/stderr to the systemd journal.

Consequence: No cleanup tasks remove existing logs, helpers, permissions or
packages. No live system is changed by this source edit. The repository's
separate command-logging contract for cooperating assistants remains in force.

Release policy: Do not ship a service-specific `chat.log`, wrapper or
unbounded debug log as a permanent service component. Use the normal
bounded service logging path (the systemd journal for this worker).
Preserve the separate controller-side `scripts/log-session.py` and shared
`chat.log` command transcript required by [CONTROLLER.md](../CONTROLLER.md).
This policy does not authorize deleting existing logs or changing live
services.


## D008 — Default new VMs to Ubuntu 26.04 LTS

Status: Accepted. Decision owner: Joy.

Context: The first golden-image integration kept Ubuntu 24.04 LTS as the default
to preserve the previous release choice. Joy explicitly requested 26 LTS instead.

Decision: The create-VM role and shared lifecycle helper default to
deepthot-ubuntu-26-04, accepted template 1000. An explicit vm.template can
select another release.

Consequence: Newly created VMs that omit a template use Ubuntu 26.04 LTS.
Existing VMs are not rebuilt or upgraded by changing this default.

## D009 — Deepthot IP address allocation

Status: Revised draft for review, December 14, 2026.

Keep existing assignments on `192.168.42.0/24` when planning ranges.
The table includes both endpoints. A single address in a category preserves
a particular assignment. Use the larger blocks for new allocations.

| Last octet | Category | Existing names or purpose |
| --- | --- | --- |
| 0 | Network address | |
| 1–9 | Critical infrastructure | router .1, services .2, heartogold .3, ipa and ipa-ca .4, pve .5, h2gt2g .7, auth .8 |
| 10–14 | Systems | printer .11 |
| 15–16 | Applications | dmz .15 (www), mailcow .16 |
| 17–29 | Systems | pbs .17, TrueNAS .18, k8s-cont1 .21 |
| 30–50 | Applications | New application hosts |
| 51–69 | Unassigned | teddy .69 is in DNS, role unconfirmed |
| 70–99 | Assigned user machines | giles .98, willow .99 |
| 100–114 | Dynamic physical computers | 15 slots |
| 115 | Systems | Temporary TrueNAS address during migration |
| 116–125 | Dynamic physical computers | 10 slots |
| 126–129 | Unassigned | |
| 130–149 | Applications | arr .131, eddie .132 |
| 150–199 | IoT | 50 slots, proposed before VLANs |
| 200–239 | Dynamic VMs | plex .201, netbird .203, valheim .204, haos .207 |
| 240–254 | Unassigned | |
| 255 | Broadcast address | |

### How existing assignments shape the plan

The [previous draft](https://github.com/denebeim/mostly-harmless/blob/4a6ec28/docs/decisions.md#d009--deepthot-ip-address-allocation)
placed IoT at .200–249 and VMs at .160–199. Keeping Kea's current VM pool
avoids moving four active leases. A dynamic VM keeps its lease regardless
of workload. For a permanent assignment, use the workload's category.
For example, Home Assistant is a system and Plex is an application.

The December 14 check used forward answers from LAN BIND on services
(`127.0.0.1:5353`), `/var/lib/bind/managed-hosts.csv` and Kea lease data.
A DNS name alone does not establish a permanent allocation. In particular,
the thermostat at .76, Chromecast at .82 and Wemo at .112 illustrate how
current dynamic records span the planned user and physical pools.
Keep those leases valid until the devices are identified and migrated.
The proposed IoT block also has existing leases, including .170, .188
and .195. Reconcile them before enabling it.

### TrueNAS transition to .18

TrueNAS belongs in Systems at .18. On December 14, 2026, VM 310 gained
.18/24 as a persistent secondary address on ens18. The primary remains
.115/24. HTTPS and NFSv4 responded on both. Keep the .115 reservation
until every client has moved and the old address has been retired.

At cutover planning time, Heartogold and PBS still used NFS on .115.
Heartogold resolved truenas and san2 via /etc/hosts. LAN DNS and local
hosts entries for freenas also used .115. Changing a name alone leaves
active NFS mounts on the old address. Check active sessions and remount
clients in a planned migration before retiring .115. The movie copy uses
the direct NFS paths /srv/san/video and /srv/san2/video on Heartogold.

### Sizing the dynamic pools

Physical computers can use 25 slots until assigned a permanent address.
Keep the TrueNAS reservation at .115 outside both dynamic blocks.
A known user computer can move to .70–99.

Size the VM pool by simultaneous DHCP leases. Several applications can
share one VM address through separate ports or hostname routing. A VM
with two interfaces that each obtain a lease from this pool uses two slots.
Plan separately for dedicated service addresses, such as Kubernetes load
balancer IPs, and keep them clear of dynamic leases.

Thirty simultaneous VM leases leave ten slots.

### Before VLANs

Keep all clients on `192.168.42.0/24` until VLANs are available. The IoT
range groups devices for administration. It provides no traffic isolation.
The configured `192.168.43.100–250` pool is outside this interim plan.
Unclassified space can already be occupied.

On December 14, 2026, 22 of 39 active leases in .70–199 had names suggesting
IoT devices. This snapshot excludes offline devices and cannot identify every
client. None of the active leases matched the two IoT prefixes in the
[Kea template](../roles/services/kea/templates/kea-dhcp4.conf.j2).
Inventory devices and verify classification before shrinking the user pool.

### DMZ and www

On December 14, LAN BIND answered both
`dmz.local.deepthot.org` and `www.deepthot.org` with 192.168.42.15.
The [www deployment](../ai-twiddles/www/compose.yaml) runs nginx on DMZ.
Traefik selects the site by hostname. The current deployment needs one LAN
address for the DMZ host and no separate allocation for www. The name
alone says nothing about network isolation.

### How to use this decision

Check live BIND records, Kea reservations and leases before assigning an
address. The [managed hosts](../roles/services/bind9/files/hosts.csv) and
[Kea defaults](../roles/services/kea/defaults/main.yaml) describe the
repository configuration. A DHCP pool change does not revise this policy.

On December 14, 2026, the active controller's `/etc/kea/kea-dhcp4.conf`
configured .70–199 for user machines. The [capacity increase](https://github.com/denebeim/mostly-harmless/commit/439b2423fbbe09328a95bec52a8d3ce9903d19e2)
extends beyond .70–99 into addresses still used by existing hosts.
FreeNAS and Eddie had reservations.
Arr had a DNS record at .131 and no Kea reservation. Reconcile leases and
capacity before narrowing the pool. This decision authorizes no live changes.

The [original handoff](https://github.com/denebeim/mostly-harmless/blob/88ed7290da8fdb0e3988da3afc49977349214668/ai-twiddles/gemini/isc-services/HANDOFF.md#L20-L31)
and `6732541:WORKLOG.md` (lines 976–978) preserve the history.


## D010 — Self-hosted DMZ edge, WireGuard admin access, and service-owned ports

Status: Accepted. Decision owner: Joy (recorded December 16, 2026).

Context: External connectivity and mail routing were discussed during Mailcow
recovery. Public DNS is served by Cloudflare while private DNS is served by
local BIND. Remote administrative access previously routed SSH through `dmz`,
but now uses WireGuard VPN.

Decision: Deepthot remains self-hosted with `dmz` (VM 216, aka `www`) as the
internet-facing edge for external traffic and well-known internet service
ports (such as SMTP port `25`), while WireGuard VPN handles remote
administrative access. Cloudflare Tunnels may be evaluated later, but are not
part of the current architecture. Do not expose administrative SSH through
`dmz`.

Each service playbook declares its required ports and exposure policy. Shared
infrastructure provides reusable mechanisms that implement those declarations.
Reconciliation must preserve entries owned by unrelated services. Independent
service playbooks must not replace a complete shared firewall, forwarding, or
reverse-proxy configuration with only their own entries. Mailcow, for example,
owns its SMTP exposure requirements while `dmz` provides the forwarding
mechanism. The architecture should support deriving an exposure inventory
with ports, destinations, exposure scope, and owning services.

Consequence: Service port requirements live with the owning service, while
shared infrastructure applies them without removing unrelated services.
Changes to forwarding mechanisms remain separately scoped implementation work.
Cloudflare Tunnels are not current policy.

## D011 — Maintain `docs/decisions.md` on `work-log` with pull-before-edit sync

Status: Accepted. Decision owner: Joy (recorded December 16, 2026).

Context: Agents can lose local access if they run out of credits or resources.
Uncoordinated updates to `docs/decisions.md` and `WORKLOG.md` risk divergence
across checkouts and branches.

Decision: All decisions must reference existing records in `docs/decisions.md`,
and any inconsistency found by an agent must be surfaced and reconciled against
`docs/decisions.md` before proceeding. `docs/decisions.md` follows the same
governance as `WORKLOG.md` and is maintained on the `work-log` branch. Both
files must be kept synchronized by whichever agent is currently active:
pull/merge from GitHub (`origin/work-log`) before editing either file, and
push to `origin/work-log` immediately after updating.

Consequence: Cooperating agents always read and update `docs/decisions.md` and
`WORKLOG.md` on the synchronized `work-log` branch rather than leaving
unpushed local decision edits behind.

## D012 — Recoverability and composable machine provisioning

Status: Accepted. Decision owner: Joy. Date: December 16, 2026.

### Context

Mostly Harmless exists primarily to make Deepthot reconstructable and
maintainable. Joy frequently establishes working production configurations
manually and subsequently captures them in Ansible. Multiple agents contribute
to the infrastructure, and both agents and Joy need a predictable operational
interface that does not depend on remembering historical conversations,
installation sequences, or machine-specific procedures.

### Decision

Mostly Harmless is the authoritative, executable representation of Deepthot's
intended infrastructure configuration.

#### Controller execution environment

Entering the Mostly Harmless repository directory on a configured controller
shall establish the environment necessary to execute its playbooks. The
intended normal operator experience is:

```bash
cd ~/projects/mostly-harmless
ansible-playbook eddie.yaml
```

The operator should not need to remember separate environment activation,
inventory selection, or credential-loading commands for each machine. Use the
existing environment-loading mechanisms, such as `.envrc` and direnv, where
appropriate. Credentials requiring interactive authentication, including
expired Kerberos tickets, must produce clear prerequisite errors. The
controller itself must have a documented reconstruction procedure. Recovery
must not depend on the continued existence of the original controller.

#### Machine entry points

Every managed machine shall have a named playbook in the repository root.
Running that playbook shall idempotently converge the machine from an absent
or partially configured state toward its intended production configuration,
subject to documented external dependencies and recovery requirements.

Examples include `services.yaml`, `ipa.yaml`, `truenas.yaml`, `pbs.yaml`,
`eddie.yaml`, `dmz.yaml`, `mailcow.yaml`, `arr.yaml`, and `plex.yaml`.
These names illustrate the intended interface. They do not authorize creating
or restructuring these playbooks as part of this decision.

The machine playbook is the composition layer. It declares the machine's
identity, resources, capabilities, services, and their required execution
order.

#### Composable provisioning and services

Machine playbooks compose independently executable provisioning and service
playbooks maintained in appropriate subdirectories. Reusable roles provide
the underlying implementation.

Machine-level capabilities include, where appropriate, VM provisioning and
operating-system configuration, network configuration, FreeIPA enrollment in
`LOCAL.DEEPTHOT.ORG`, Docker installation, storage access, and machine-specific
users and privileges. Not every machine requires every capability.

Service playbooks declare and verify their prerequisites, assume the target
machine has been prepared to receive the service, and own the service
installation, configuration, and port requirements. They are independently
executable against an appropriately prepared target, converge idempotently,
and avoid silently introducing unrelated machine-wide configuration.

A service requiring Docker verifies Docker availability rather than
independently redesigning machine provisioning. A service requiring IPA
verifies the necessary identity prerequisites rather than silently enrolling
an otherwise independent machine. The root machine playbook establishes
capabilities in the appropriate order.

Preserve existing reusable provisioning mechanisms where they satisfy this
contract. The precise directory layout is an implementation detail to be
established through subsequent scoped work.

#### Recovery and configuration completeness

All non-secret configuration required for reconstruction shall be maintained
in version control. This includes internal hostnames, IP addresses, topology,
machine declarations, service configuration, storage paths, exports, automount
maps, and identity policy. Private network configuration is not inherently
secret.

Actual credentials, private keys, tokens, and other sensitive material shall
remain outside the public repository and have independent, documented recovery
mechanisms. Persistent application data shall have appropriate backup and
restoration procedures.

Authorized manual production changes must subsequently be reconciled into the
owning automation. Destructive operations, replacement of existing storage,
and restoration of persistent data require explicit recovery procedures and
authorization. Idempotent convergence does not authorize destruction or
replacement of existing data.

### Consequence

An operator should be able to reconstruct an entire machine using its named
root playbook, or reconcile an individual component using its independently
executable service playbook. A successful installation is insufficient if the
resulting configuration cannot reproduce the intended production environment.

Existing automation must be progressively reconciled against this contract.
This decision does not itself authorize restructuring or deployment.


## D013 — Mailcow TLS via local Cloudflare DNS-01 and cleanup of stale cert traps

Status: Accepted. Decision owner: Joy (recorded December 16, 2026).

Context: `dmz` (VM 216) terminates HTTPS (`:443`) for `mail.deepthot.org` using
Traefik and Cloudflare DNS-01, while mail ports (`25`, `465`, `587`, `143`,
`993`) are forwarded by the router directly to `mailcow` (VM 206,
`192.168.42.16`). Mailcow's `/opt/mailcow-dockerized/data/assets/ssl/cert.pem`
was an expired self-signed cert, and `/media/auto/public/certs/` contained an
inactive June 2025 Nginx Proxy Manager (`npm-3`) Certbot tree.

Decision: Mailcow manages its own TLS certificate locally on VM 206 using
`certbot-dns-cloudflare` (DNS-01) with a deploy hook that writes
`/opt/mailcow-dockerized/data/assets/ssl/{cert.pem,key.pem}` and reloads
`postfix`, `dovecot`, and `nginx`, keeping `SKIP_LETS_ENCRYPT=y` in
`mailcow.conf`. Retire and remove inactive/stale certificate artifacts such as
`/media/auto/public/certs/` so future operators and agents do not mistake them
for active infrastructure.

Consequence: Mailcow TLS renewal is self-contained in the Mailcow VM/playbook
with no cross-VM cert sync from `dmz` and no `:80` conflict with `dmz`.


## D014 — Classic sudo (/usr/bin/sudo.ws) on Ubuntu 26.04 FreeIPA clients

Status: Accepted. Decision owner: Joy (recorded December 19, 2026).

Context: Ubuntu 26.04 (`deepthot-ubuntu-26-04`) defaults `/etc/alternatives/sudo`
to `sudo-rs` (priority 50), which does not implement `libsss-sudo` /
`sudoers: sss`. As a result, FreeIPA `admins` and `docker-admin-access`
sudo rules fail on Ubuntu 26.04 IPA clients even when `sssd` and
`libsss-sudo` are installed and configured. Classic `sudo`
(`/usr/bin/sudo.ws`, priority 40) is already installed on the image.

Decision: Configure `roles/machines/ipa` to switch the `sudo` alternative to
`/usr/bin/sudo.ws` whenever `/usr/bin/sudo.ws` is present so FreeIPA
SSSD sudoers rules work immediately on Ubuntu 26.04 hosts. Track whether to
also bake this alternative into the `deepthot-ubuntu-26-04` golden image
separately in issue #120.

Consequence: IPA-enrolled Ubuntu 26.04 guests honor centralized FreeIPA sudo
rules without modifying non-IPA guests, and the trade-off between keeping
`sudo-rs` on non-IPA hosts versus baking `sudo.ws` into the golden image is
revisited during the next golden-image pass (#120).

## D015 — Deepthot presentation is opt-in via Homepage entry routes

Status: Accepted. Decision owner: Joy (December 20, 2026).

Context: Joy approved the Deepthot Homepage concept and explicitly clarified
that ordinary service URLs must continue to display their current interfaces.

Decision: Only an entry route selected through Homepage may apply the current
Deepthot aesthetic to an application. Direct native service URLs keep their
existing interfaces and authentication; do not modify global application CSS
or rely on global theme cookies. Reuse Authentik SSO where the app supports it;
never bypass native authorization. Public, household and administrator views
must be separated by actual server-side access controls, not just hidden links.

Consequence: Validate separate themed origins and supported authentication per
application under #98 and #123. Keep native UI if an isolated adapter is not
yet supported. This decision is not permission for production cutover.

Scope amendment, December 26, 2026: Joy prioritizes a straightforward
authenticated www landing page with role-dependent navigation (#123).
Preserve artwork and public pages; use native application links and
server-enforced public/household/administrator separation. Theming or
embedding applications (#98) is deferred and is not an SSO or landing
page acceptance dependency. Existing private origins, network boundaries and
application authorization remain unchanged.

## D016 — Separate reusable automation from private site configuration

Status: Accepted. Decision owner: Joy. Date: December 20, 2026.

[Migration #127](https://github.com/denebeim/mostly-harmless/issues/127)
amends D012. The public parent and the private revision pinned at
`pii/` together describe the intended installation. Keep site-specific
values and operational evidence private, including non-secret topology.
Define each value once and derive its consumers. Public examples and
tests use synthetic data. Credentials remain outside both repositories.

Recovery requires independent access to both Git repositories and the
secret store. Refuse to apply configuration without the matching clean
private checkout and valid required inputs. Keep unrelated work on hold
until Joy accepts the migration. History remediation and production
rollout require separate approval.

## D017 — Use short host names and derive DNS names

Status: Accepted. Decision owner: Joy. Date: December 20, 2026.

For [#127](https://github.com/denebeim/mostly-harmless/issues/127),
store the short host label once. Use it for human-facing references.
Construct fully qualified names where required from the label and
private domain configuration. Search the local subdomain first, then
the parent domain. Keep local-only hosts in the local namespace.
Routing domains alone do not implement a resolver search list.

This specifies intent. Changes to running resolvers require separate
approval and checks on the affected clients.

## D018 — Entry-point-independent web single sign-on

Status: Accepted. Decision owner: Joy (December 23, 2026).
Tracking: [#136](https://github.com/denebeim/mostly-harmless/issues/136).

Decision: FreeIPA remains the authoritative directory for users and groups;
Authentik is the web SSO broker. Native service URLs and Homepage navigation
must have equivalent authentication behavior. A valid application session
proceeds normally. Without one, the service initiates authentication with
Authentik, which reuses its own SSO session or prompts the user if necessary.
The service then establishes its independent session and returns the user to
the authorized destination. Homepage is optional navigation, not an identity
provider or required first entry point.

Prefer native OIDC where supported. Verify supported alternatives and record
exceptions; proxy authentication alone is not proof of a native session.
Application authorization, network boundaries, TLS and independent local
break-glass access remain enforced. D018 supersedes D015 only insofar as
D015 preserved existing native authentication behavior; presentation remains
separate and aesthetic work is deferred. Reconcile each integration through
its owning automation under D012/D016/D017, with rollout and rollback reviewed
per service. Verify the FreeIPA/Authentik foundation first.

Sequence amended by Joy on December 26, 2026: restore previously configured
running applications (Mailcow, then Eddie/Hermes) first. Integrate other
running services next, including Heartogold, PBS and TrueNAS. Restore
stopped applications such as Mastodon afterward. Leave unused Portainer
untouched. The SSO contract above is unchanged.

SSH/Kerberos and centralized privilege management are separate investigative
work; this decision does not authorize passwordless sudo, forwarded root
privileges, a new SSH CA, production changes or automatic merges.

## D019 — Consumer-owned storage provisioning

Status: Accepted. Decision owner: Joy (December 28, 2026).
Tracking: [#60](https://github.com/denebeim/mostly-harmless/issues/60).

Use reusable declarative NAS roles invoked by the playbook that consumes
storage. A consumer declares each share or bucket once; its workflow ensures
server-side resources exist before configuring client mounts or IPA automount.
Do not create independent per-share provisioning playbooks. Reuse the
arensb.truenas collection where suitable and fill gaps through the supported
TrueNAS middleware interface. Keep vendor appliance installation/recovery
separate from share provisioning. No production rollout or home migration is
authorized by this architectural decision alone.

## D020 — Compose project layout for dedicated application hosts

Status: Accepted. Decision owner: Joy (December 28, 2026).
Tracking: [#147](https://github.com/denebeim/mostly-harmless/issues/147).

On dedicated single-application hosts, the application service account's
home is the Compose project root. Keep the Compose file and environment
configuration there; put checked-out upstream source in a separate
directory and persistent bind-mounted state below `data/`. Use relative
bind mount sources. This separates configuration, replaceable source,
and runtime state without unnecessarily nesting the project. Protect
secrets, and isolate application state and engine storage from the OS
disk as applicable. Do not automatically relocate existing deployments.
