# Deepthot Ansible controller

Run playbooks from this checkout. Under D012, Mostly Harmless is the
authoritative, executable representation of Deepthot's intended configuration.
The separate `~/ansible/deepthot-configuration` checkout may provide
operational context, but it does not replace the tracked source of truth.

## Operating contract

- Update the root README playbook index in the same change whenever a tracked playbook is added, moved, removed, or changes purpose.
- Keep text source files formatted for people to read. Use multiline strings for embedded scripts and templates, and break dense expressions at meaningful boundaries. Avoid long escaped-newline strings or compressed runs of statements when ordinary lines make the structure easier to follow. When compact output is useful, generate it during the build or deployment and keep the readable source in Git.
- Use the ticket checkpoint described in [AGENTS.md](AGENTS.md). Continue the existing `WORKLOG.md` practice until the [board cutover](docs/project-board.md#cutover-check) is verified; preserve its history afterward.
- Append command stdout/stderr to untracked `chat.log`. Use `python3 scripts/log-session.py COMMAND ...`; it redacts secret-like values and private PEM blocks before writing/displaying output. Never print credentials or raw private configuration deliberately; Ansible secret tasks must use `no_log`.
- D016 amends D012. Keep site-specific reconstruction data in the
  pinned private submodule. Use synthetic fixtures in public examples.
  Follow [the migration and recovery guide](docs/private-site-configuration.md).
- Keep credentials, private keys, tokens and other sensitive material outside
  the public repository, with independent documented recovery mechanisms.
  Persistent application data needs appropriate backup and restoration
  procedures. Destructive operations and replacement or restoration of
  persistent data require explicit recovery procedures and authorization.
  Never commit `.envrc`, inventory secrets, ticket caches, private
  certificates/keys or the private Pi-hole TOML.
- Under D012, every managed machine has a named root playbook as its composition layer. It declares machine identity, resources, capabilities, services and execution order, then composes independently executable provisioning and service playbooks. A service verifies its prerequisites, owns its installation, configuration and port requirements, and avoids unrelated machine-wide changes. This is the accepted contract. Reconcile existing automation progressively and track gaps. Current shared VM entrypoints and reusable roles remain in place.
- Do not add permanent fix/repair playbooks. Apply changes through owning automation, record the result, and update the owning role.
- A service playbook declares its required ports and exposure policy. Shared infrastructure implements those declarations while preserving unrelated services' entries (D010).
- VM tags select optional applications. Optional application roles reconcile both the present and absent states. Eddie preserves the live Proxmox `librechat` tag and declares Ollama and Hermes as core features. An empty tag list is supported on general-purpose guests. IPA is optional and handles identity and automount. BIND9 serves LAN DNS.

## Future work and decisions

Use the [Mostly Harmless roadmap](https://github.com/users/denebeim/projects/2)
for future projects and deferred work. Operational guides should link to the
roadmap items rather than maintain competing task lists. Keep dated work-log
entries as history, not a second live roadmap. A roadmap entry is not deployment
authorization; check its current status, prerequisites and review requirements.

Before acting on a new direction, read
[the authoritative decision record](https://github.com/denebeim/mostly-harmless/blob/work-log/docs/decisions.md)
and the owning issue and configuration. Read the record without switching the
implementation checkout:

```bash
git fetch origin work-log
git show origin/work-log:docs/decisions.md
```

All decisions must reference existing records in the authoritative file. If
you encounter an inconsistency, surface and reconcile it before proceeding.
The decision record shares `work-log` branch governance with `WORKLOG.md`:
fetch and fast-forward or reconcile with `origin/work-log` before editing
either file, then push promptly after updating (D011). If a concurrent update
prevents a fast-forward, fetch and reconcile before retrying. Never force-push.
If the request conflicts with an existing choice, tell Joy what was chosen and
why before making the reversal. Allow deliberate changes. Record which decision
is superseded and the reason. Do not ask for repeated permission when the
current instruction clearly acknowledges and replaces the earlier choice.

## Review and acceptance

Develop in an isolated checkout and keep experiments under the appropriate
`ai-twiddles/` directory. Assistants may commit and push to their scoped pull
branches. Address review feedback and move deployable files to the regular
layout on the pull branch. For functional changes, create an acceptance branch
from current main and target the pull request there. Docs-only changes may
target main for owner review. Joy reviews the concrete diff and performs the
first merge. Joy approves and performs the second merge into main. Keep
`WORKLOG.md` and `docs/decisions.md` updates on the separate `work-log`
branch. Persist issue checkpoints before significant production operations,
after verified results, after meaningful implementation increments, and
before pausing or handing off. Record exact revisions and evidence links.

## Intended operator experience

D012 establishes the accepted target for a configured controller. Entering the
repository should load the environment required by its playbooks, so the
ordinary machine workflow is:

```bash
cd ~/projects/mostly-harmless
ansible-playbook eddie.yaml
```

Use the existing private environment-loading mechanisms, including `.envrc`
and direnv where appropriate. Operators should not need to remember separate
activation, inventory, or credential-loading commands for each machine.
Interactive prerequisites such as an expired Kerberos ticket must produce
clear errors. Document how to reconstruct the controller independently of the
original controller. The setup commands below describe the current manual
bootstrap. They do not claim that the accepted one-command environment is
fully implemented.

## Controller reconstruction and current setup

Clone the repository onto the controller and restore its private `.envrc`,
inventory inputs and credentials from their independently maintained recovery
sources. They are intentionally absent from Git. The repository cannot by
itself recover those private values. This is the documented bootstrap sequence
for a configured controller:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-controller.lock.txt
.venv/bin/ansible-galaxy role install -r roles/requirements.yml -p roles/galaxy_roles
.venv/bin/ansible-galaxy collection install -r collections/requirements.yml -p collections
source .envrc
python3 scripts/log-session.py .venv/bin/ansible-playbook eddie.yaml --ssh-common-args='-F /dev/null'
```

The private `.envrc` selects the project Python and inventory environment.
When direnv is configured, entering the repository loads that environment. The
sequence above still shows the current manual bootstrap and invocation. D012's
accepted target is for a configured checkout to load the environment
automatically, after which the operator runs only the named machine playbook.
A valid controller Kerberos ticket (`kinit admin` if needed) is required for
a new `ipa` enrollment and for managing the Docker sudo rule on hosts with both
`ipa` and `docker` tags. Expired or missing interactive credentials must
produce clear prerequisite errors. Untagged guests and the local Hermes account
do not need a ticket.

`create_vm.yaml` provisions/base-bootstraps, `join_deepthot.yaml` joins tagged clients, and `install_docker.yaml` configures tagged Docker hosts. `vm.yaml` composes these and the optional applications. Invoke a shared entrypoint with a private `-e @vm-spec.json` declaration, or use a minimal machine file such as `eddie.yaml`. Destructive cleanup is a separately reviewed operation, never implicit in provisioning.

A declaration requires `vm.name`, `vm.id` and `vm.ip`. Defaults: node/storage `heartogold`, template `deepthot-ubuntu-26-04`, 2 cores, 2048 MiB, 12G root disk, serial console, gateway `192.168.42.1`, DNS `192.168.42.2`, domain `local.deepthot.org`. Declare `vm.tags: []` for no optional roles. Disks only grow; NIC MACs are preserved. `vm.first_boot_updates` defaults true and requests a cloud-init package upgrade on first boot; set it false for offline or controlled builds. `vm.update_packages` separately defaults false and requests an Ansible upgrade on playbook runs; acceptance test guests do not upgrade. `vm.local_users` creates local service accounts; `vm.docker_members` optionally enforces exact Docker group membership. Eddie declares only local `hermes` in that group.

First-use SSH trust is isolated by VM ID and MAC, then checked/refreshed through the newly installed guest agent into that same file. It initially relies on the controlled LAN/expected IP (TOFU); it is not a claim of cryptographic pre-boot identity verification. Existing pins reject unexpected changed keys. No global host-key checking is disabled.

## Eddie and shared inference

Eddie is VM 314 at `192.168.42.132`, with the K5200 passed through at host `0000:81:00`. Its GPU runs local Qwen via Ollama's Vulkan backend; do not assume modern CUDA support. Eddie keeps `ollama_listen_host: 0.0.0.0` and a controller-side LAN API check. Other hosts default to loopback. Native desktop clients may use `http://192.168.42.132:11434/v1`; only trusted LAN access is intended. No firewall manager, public forwarding or broad browser-origin permission is added.

```bash
curl --fail --noproxy '*' http://192.168.42.132:11434/api/version
curl --fail --noproxy '*' http://192.168.42.132:11434/v1/models
```

Hermes runs in the pinned official Docker image. Its private persistent data is under `/opt/hermes/data`, with a shipped `default` profile and an Ansible-managed `local` profile that uses Ollama. Both profiles use one shared gateway. The image supervises the gateway as the local Hermes UID. Ollama and its NVIDIA/Vulkan driver stay on the host; container-to-host inference uses loopback. The agent is not given the host Docker socket or Joy’s home directory. The dashboard is disabled.

On Eddie, an authorized administrator can list profiles and open the local CLI:

```bash
sudo docker exec -u hermes hermes hermes profile list
sudo docker exec -it -u hermes hermes hermes -p local chat
```

The original native installation and files are retained for rollback; its services are disabled after migration. See `HANDOFF.md` for state and rollback. Laptop files remain the source of truth; see `HERMES-DESKTOP.md` for the proposed workload split. The old one-off recovery entrypoints remain in Git history.

See [LibreChat on Eddie](roles/librechat/README.md) for tag reconciliation, site and vault settings, and acceptance checks.

## Central Docker administration

Authenticate at SSH login. IPA group `docker-admins` controls passwordless `sudo docker` through rule `docker-admin-access` on explicitly listed enrolled hosts. This is root-equivalent access; manage the group in IPA. Keep the host-local `docker` group for service accounts. On enrolled Docker hosts, the Docker role also grants direct socket access to the same IPA `docker-admins` group through a numeric-GID ACL; no per-user list or `.envrc` membership variable is used. A socket-unit override reapplies the grant when the socket is recreated. Reconciliation updates the live ACL without restarting Docker. Set `docker_ipa_socket_access: false` to remove this role's direct-access grant while retaining the separate IPA sudo policy. No Docker TCP listener is needed.

The directory policy is a POSIX `docker-admins` group, the `/usr/bin/docker` sudo command, and the enabled `docker-admin-access` rule for that group and command with option `!authenticate` and order 100. The Docker role adds the enrolled FQDN idempotently for guests tagged both `docker` and `ipa`, using the controller ticket. Direct host membership was verified on this deployment. On retiring a host, remove its rule membership and IPA host record, then remove its scoped SSH trust artifacts. A Docker-only or DMZ VM is outside the IPA rule.

## Golden images

The dedicated workflow is documented in [golden images and cloud-init](docs/golden-images.md).
Its monthly worker builds and tests candidates before promoting owned templates.
It does not rebuild existing guests or generic-bootstrap vendor appliances.

## Verification

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Record real deployment results separately from syntax or unit checks. Do not
call a partial run accepted. For each verification, record its scope, target,
and evidence. A successful manual repair must be reconciled into the owning
automation. Track any remaining reconciliation in an issue even when the
operational incident is resolved. Update the current ticket checkpoint before
stopping.

## Monitoring and inventory tags

Use literal Proxmox tags in VM declarations. In Ansible use `tag_<literal>`
for both dynamic inventory and the in-memory groups from VM provisioning.
For example, list candidates with `ansible 'tag_monitoring:&running' --list-hosts`.
Status, OS, pool and metadata groups remain separate. Reserve the `tag_`
prefix for capabilities. Update local selectors that used bare tag names.
The lifecycle introduced these groups in d0849ca after the inventory import
in 46db21c. Rerun provisioning with fresh inventory after removing tags,
because Ansible adds memberships cumulatively within one invocation.

Run `ansible-playbook monitoring_plan.yaml --check` with the clean pinned
private checkout. Review the selected hosts locally. The controller uses
the guest agent's OS and unique IPv4 address on the private LAN. Only running
Ubuntu guests with `tag_monitoring` qualify. Debian can identify a storage
appliance. HAOS, unknown systems and stopped guests are excluded. They need
separate vendor-supported integration. A Docker capability additionally
selects cAdvisor. Missing or ambiguous addresses fail the plan.
Use `-e target=HOST` for a canary. Do not use `--limit`, which can skip
controller validation. Inventory and file discovery refresh on each run,
not continuously. Removing the monitoring tag drops discovery on refresh.
Decommission existing listeners separately before withdrawing that tag.

### Proposed acceptance sequence for #134

1. Obtain rollout approval, verify backups and snapshot affected guests.
   Check for existing port and container ownership, guest-agent identity,
   Docker support, host firewall policy and the private pin. Stop on conflict.
2. On an approved plain Ubuntu canary run
   `ansible-playbook configure_monitoring.yaml -e target=HOST`. Repeat on one
   Docker canary. Verify metrics from the collector and rejection from outside
   the LAN, including after restart. Both backends stay on loopback. A dedicated
   socat service binds each LAN address with a source range check. No shared
   firewall rules change. Confirm a second run makes no changes.
3. Use an approved dedicated running Ubuntu Docker guest tagged for monitoring.
   Only for a separately approved new guest, run `provision_monitoring.yaml`
   with explicit `monitoring_vm_name`, `monitoring_vm_node`, `monitoring_vm_id`
   and a preallocated private host record. Refresh inventory after provisioning.
   Supply GRAFANA_ADMIN_PASSWORD from the controller secret environment.
   Run `ansible-playbook monitoring_host.yaml -e monitoring_vm_name=HOST`.
   This publishes the full eligible set. Expect pending guests to be down
   until their exporters are installed. Host networking preserves the LAN
   source for self-scrapes. Central APIs bind loopback. Forward Grafana
   over SSH to port 3000. Check both datasource health endpoints, Prometheus
   targets, and fleet, storage and container queries against the canaries.
   NFS panels require an active mount. Loki needs a separate log sender.
4. After canary acceptance run the exporter play serially for remaining
   approved guests. Refresh central discovery, require all expected targets
   up, check service continuity and repeat for idempotence. On failure stop,
   restore affected configuration or snapshots and recheck original services.
   Keep snapshots through verification. Never remove monitoring volumes
   as part of rollback.
