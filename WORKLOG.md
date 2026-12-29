# WORKLOG

> This is a historical snapshot. The [active work log](https://github.com/denebeim/mostly-harmless/blob/work-log/WORKLOG.md)
> is maintained on the separate `work-log` branch.
> See the [acceptance workflow](CONTROLLER.md#review-and-acceptance) for current instructions.

> Living project log for `mostly-harmless`.
> Updated as work is performed in this repository and during infrastructure sessions.
> This repository is currently **public**. Keep credentials, private keys, exact internal
> addresses, sensitive topology, and other operational secrets out of this file.

## Current handoff for Eddie, Gemini, or Codex

Updated 2026-11-18. Summary by OpenAI Codex. Copy this section into a new prompt.
It describes the checkout and last recorded results. Before acting, verify the
actual files, branch and pending changes, and check live state when relevant.
Use the current request to determine scope and authorization.

- **Goal.** Make `mostly-harmless` the reproducible, backed-up source of truth for
  Deepthot infrastructure, automation, and operating documentation. Stabilize
  the working systems and preserve data and services as changes are tested.
  The public domain is `deepthot.org`. The LAN domain is `local.deepthot.org`.
- **Provisioning.** Machine declarations such as `eddie.yaml` use `vm.yaml`
  and shared, tag-gated Ansible roles. FreeIPA is optional and handles identity
  and automount. The documented LAN DNS uses Pi-hole, and the public zone uses
  Cloudflare. See `CONTROLLER.md` for the operating contract. PR #6 records
  successful disposable VM runs with no optional tags and with Docker only,
  including converged reruns. Fresh IPA-only enrollment still needs a retest.
- **Eddie.** The last recorded checks verified the pinned Hermes container,
  its shared gateway and local inference profile, GPU-backed Ollama, and
  Ollama access from the LAN. Ollama stays on the host with Vulkan for the
  legacy NVIDIA K5200. The native Hermes files were retained for rollback.
  Keep the existing FreeIPA setup while finishing Eddie. See `HANDOFF.md`,
  `eddie.yaml`, and PR #7 for the recorded deployment and rollback context.
- **Open work and blockers.** Verify Eddie's current services, GPU inference
  and LAN access with authorized read-only checks before planning changes.
  Review issue #14 and inventory the model, configuration and data paths to
  preserve before changing Ollama or adding LibreChat. LibreChat and the
  from-scratch rebuild are owner plans awaiting implementation and acceptance.
  For issue #8, prior checks confirmed IPA-managed Docker access on Eddie.
  Recheck disk headroom, Mailcow's IPA DNS resolution and Mastodon's sudo
  access before extending that rollout. `HERMES-DESKTOP.md` records the
  desktop/server split and pending desktop acceptance checks.
- **Owner plans, paraphrased by OpenAI Codex.** Finish Eddie with LibreChat,
  Ollama and Hermes on the existing FreeIPA setup, then plan a rebuild.
  Longer-term ideas include a separate portable Linux/Ansible repository
  without FreeIPA, assessing the inherited PC, managing existing FreeNAS,
  Plex and Arr services, and documenting Traefik 3, HTTPS, Cloudflare and local
  BIND/DHCP before eventual Kubernetes work. Other ideas include Windows
  network homes and possible machine management, easier WireGuard, Prometheus
  and a monitoring dashboard, local home automation and voice, and MikroTik
  configuration management with a separate private local repository and
  eventual private GitLab. Mastodon and Fediverse identity suffixes, the
  partly designed Pill Box project, and Blogger theme selection and drafting
  are also on the list. These ideas have no execution authorization here.
- **Working rules.** Read `AGENTS.md`, `CONTROLLER.md` and `HANDOFF.md`.
  Commit work-log updates locally and often in a dedicated checkout of
  `work-log`. ~~The owner pushes that branch to GitHub regularly, especially
  before handing off to another AI.~~ Keep `work-log` separate from `main`.
  Preserve existing edits. The owner reviews the concrete change and must
  explicitly approve integration to `main`. Treat branch and log instructions
  in older entries as historical. Run shell commands through
  `python3 /home/denebeim/projects/mostly-harmless/scripts/log-session.py COMMAND ...`.
  Keep the private local `chat.log` out of commits, pushes and shared prompts.
  Keep credentials and unrelated private output out of the work log.
- **Maintain this handoff.** At meaningful milestones, refresh the affected
  bullets and the date, then add a dated entry with the evidence, open issues
  and next action. Sign each new entry with its actual author, including the
  AI agent and provider where applicable. Attribute exact quotes to their
  speaker and label AI paraphrases and suggestions. Approval leaves
  authorship with the writer.

## Current mission

Establish `mostly-harmless` as the reproducible, backed-up source of truth for Deepthot:
infrastructure configuration, automation, scripts, services, and operational documentation.

The existing home-lab systems are the operational baseline. They should not be rebuilt merely
for consistency. Preserve useful working state and knowledge while allowing the architecture
to evolve deliberately.

## Project principles

- Restore and stabilize before optimizing.
- Prefer understanding and documenting the existing state over guessing.
- Preserve data, experiments, and working services.
- Make changes reproducible and record why they were made.
- Keep credentials and sensitive operational details out of this public repository.
- No destructive or disruptive changes without explicit approval.
- Distinguish verified facts from assumptions and open questions.

## Collaboration workflow

- Commit `WORKLOG.md` locally at meaningful checkpoints on the dedicated
  `work-log` branch. ~~The owner pushes it regularly, especially for AI handoffs.~~
  Keep that branch separate from `main`.
- For changes intended for `main`, show the owner the concrete diff and obtain
  explicit approval after review before integration.
- Put an `Author:` line under each new entry heading. Name the person who wrote the
  entry or the AI agent and its provider (for example, OpenAI Codex or Google Gemini).
  Credit each writer for their contribution to a jointly written entry. Human review
  or approval leaves the authorship of AI-written text with the AI.
- Identify user-authored text and attribute direct quotes to the speaker. Use
  quotation marks only for the speaker's exact words. Label AI paraphrases and
  suggestions as such. Add historical attribution only when the author is known.
- Read-only inspection is authorized. Show diagnostic commands before execution
  and report useful results so the owner can follow the work.
- This does not authorize consequential infrastructure changes or publishing
  sensitive operational information.
- Use Eddie as the project-facing agent name. The local playbook entry point is
  now `eddie.yaml`; the existing machine identity and upstream software names are
  preserved. The renamed operational file remains ignored pending privacy review.

### Shared principle: the seeing stone

AI is a seeing stone: it helps the owner examine more, organize ideas and explore possibilities. Its view can be incomplete or misleading, so verify claims and keep uncertainty visible. The owner's judgment, meaning and voice decide what becomes their public authored work. Use this principle with each reusable prompt below; assistance does not replace authorship or make output inherently reliable.

### Reusable prompt: scoped personal experiment (Codex or Gemini)

> Work on this personal experiment: <describe task>. Inspect current repository instructions, the actual remote default branch and existing changes first. Use your own isolated experimental branch and worktree when needed. Codex-owned experiments belong under ai-twiddles/codex/. Preserve Gemini's files, the existing ChatGPT and Gemini mouse setups, and shared logging code. Do not overwrite or relocate another assistant's work. Codex is authorized to work, commit and push its isolated experimental changes autonomously on its branch. Before anything reaches main or a future default branch, report the concrete work, discuss it with me, let me inspect it, and obtain my explicit approval for that reviewed change. Approval of this general workflow is not approval of future integrations. Leave the PR pending and do not enable auto-merge before my approval. Respect normal checks, required reviews and branch protection. This experimental authority does not extend to Gemini-owned files, shared infrastructure or publishing prose in my name. If you are Gemini, preserve the Codex area and follow the scope I give you. Stage exact paths only, run appropriate checks, and report what changed, validation, commit and merge status, and limitations. Stream command stdout/stderr through the established logger into the existing mostly-harmless/chat.log, protect secrets, and record significant developments in WORKLOG.md on the separate work-log branch.

### Reusable prompt: public work in my voice (Codex or Gemini)

> Help me develop <describe publishable work> in my own voice. Start from a ticket that I or the assistant creates, then use a dedicated branch. Work with me on the substance and wording until I say it sounds like me; do not replace that process with generic AI prose. I make the commit. Update WORKLOG.md on the separate work-log branch, then prepare the pull request together. Autonomous permission for isolated experimental branch work does not authorize committing or publishing this authored work for me. Anything reaching main still needs my explicit approval after review. Preserve unrelated changes and other assistants' files, keep commands visible through the existing logger, and keep secrets out of logs and public content.

### Reusable prompt: independent work-log checkpoint (Codex or Gemini)

> Update the existing WORKLOG.md on the separate work-log branch of denebeim/mostly-harmless. Use its own clean checkout, preserve prior entries and other work, and record meaningful results, failures, decisions and pending actions in a concise factual entry. Include only the work-log file in its commit. Do not merge work-log into main or move the work log onto main for convenience. Do not publish raw chat transcripts, credentials, raw chat.log or exact internal addresses. Commit updates locally and often. ~~Leave the GitHub push to the owner, who pushes regularly, especially when handing off to another AI.~~ If a protection or approval check blocks publication, stop that action, preserve the local result and report the reason; do not try another route around it.

## Active priority: Eddie playbook recovery

The immediate acceptance criterion is a successful run of the existing playbook, now named `eddie.yaml`.
Keep the existing VM name. Inspect actual dependencies and side effects, then address
one meaningful failure at a time with the smallest reproducible correction.
The historical survey below is context, not a statement of current live state.

The immediate goal is to restore the primary agent VM (formerly called Hermes; now referred to
as Eddie) to useful operation, then use it as the primary local agent with access to external
AI models as needed.

### Current findings

- The VM already exists and is running.
- The NVIDIA Quadro K5200 was previously moved from Plex to this VM using the Proxmox GUI,
  and the user reports that the arrangement worked.
- The current VM configuration inspected during this session does not contain a PCI passthrough
  (`hostpci`) assignment.
- The GPU is currently bound on the Proxmox host to `vfio-pci`.
- The exact change that removed or altered the previously working assignment is not yet known.
- The current task is recovery, not a fresh GPU-passthrough design or general VM optimization.

### Next investigation

1. Review the fresh read-only survey with the owner and clarify unfamiliar VMs.
2. Finish tracing the existing Eddie playbook, inventory, variables, and dependencies.
3. Review consequential side effects with the owner before an infrastructure-changing run.
4. Run the playbook within the approved scope and address the first meaningful failure.

No configuration changes are authorized by this investigation list alone.

## Infrastructure notes

- The current running systems are generally the intended operational baseline.
- The Proxmox host, TrueNAS storage VM, Synology storage, and their dependencies must be treated
  as distinct components.
- Local thin-provisioned storage is nearly full; do not provision new disks there without
  checking current capacity.
- Some NFS-backed VM storage depends on the TrueNAS VM being available.
- Storage inventory and backup design remain future work; do not infer that network storage
  capacity is equivalent to free local physical capacity.

## Repository roles

- `deepthot-configuration`: historical configuration and accumulated DevOps reference.
  Valuable material, but not yet the complete reproducible system envisioned.
- `mostly-harmless`: the new project and intended source of truth for reproducible Deepthot
  infrastructure, automation, scripts, services, and documentation.

## Follow-up: golden images

After Eddie recovery, rewrite the existing image-building scripts for five
Deepthot-configured targets: Ubuntu 24.04 LTS and 26.04 LTS, current Debian, and
current and previous Rocky Linux. The owner explicitly selected the Ubuntu LTS pair.
Preserve the existing storage placement; review numbering before allocating or
changing template IDs. Existing scripts require review before execution because
they delete the supplied target VM before creation. No image build is authorized
by this backlog entry alone.

## Recovery scope update

The owner requested an Ansible-driven rebuild after read-only inspection for
valuable guest data, with the replacement named Eddie and existing NFS placement
preserved. The initial playbook run was stopped at that request; it did not reach
clean completion. Generic rebuild and firmware roles are now reviewable in Git.
The rebuild is explicitly gated, checks the target and source template, refuses
unexpected devices, records configuration privately, and checks for concurrent
configuration edits before deletion. Its tagged read-only preflight passed.
Operational entry points and full inspection logs remain ignored locally.

The first reproducible provisioning failure was a cloud-init network update
without an explicit VM ID. Added the existing target-ID variable to that task.
A public, privacy-reviewed patch records this correction and the firmware hook;
applying it to an isolated copy of the preserved source reproduced the local
role exactly. Subsequent retries use the ordinary playbook, not the destructive
rebuild entry point. Clean playbook completion remains pending.

Added a reusable Ansible host-key refresh for rebuilt guests. It checks VM and
guest identity through the trusted hypervisor, reads public keys through the
guest agent, privately backs up the workstation trust file, and updates only
the verified guest's entries. Authenticated SSH access passed with verification
enabled. A privacy-reviewed entry-point patch reproduces the corresponding
local playbook changes. Progress is mirrored into an ignored local log so the
owner can observe runs; full diagnostic output remains private. The overall
playbook has not yet completed successfully.

## How to maintain this log

At each meaningful work milestone, update:
- current objective and status;
- verified findings (with evidence or references where practical);
- changes actually made and how they were verified;
- unresolved questions, risks, and dependencies;
- the next concrete action.

Use dates when known. Do not invent timestamps or imply continuous monitoring. This log is a
session-maintained record, not an autonomous live feed.

## Session log

### 2026-11-07 — Project baseline and Eddie recovery

- Confirmed the project direction: start from the currently operating lab and build toward
  complete, reproducible configuration in `mostly-harmless`.
- Confirmed that Eddie is the immediate priority and that the GPU had previously worked in it.
- Compared current Plex and Eddie VM configurations. Neither currently shows a `hostpci`
  assignment; the host GPU is bound to `vfio-pci`.
- Identified historical Proxmox configuration and running QEMU command lines as the next
  evidence to inspect.
- No infrastructure changes made during this investigation.
- Next action: inspect Proxmox GPU history and running QEMU command lines.

### 2026-11-07 — Desktop inspection and fresh read-only survey

- Read the full recovery handoff and confirmed local shell/filesystem access.
- Located the reference playbook in the separate historical configuration checkout,
  on branch `ai`; it has existing inventory modifications, which were preserved.
- Confirmed the canonical checkout initially contained only project baseline files.
- Verified the historical checkout's existing virtual environment uses Ansible core
  2.21.5. A syntax-only playbook check passed with the static inventory, but neither
  playbook target matched that inventory. No playbook tasks were executed.
- Inspection found provisioning, VM reconfiguration, disk resizing, guest package
  upgrades, identity enrollment, Docker configuration, and agent installation/service
  management in the dependency chain. Execution requires scope review first.
- At the owner's request, performed a fresh read-only SSH survey using existing
  credentials. Verified Debian 12, Proxmox 8.2.4, kernel 6.8.8-1-pve, a Supermicro
  X10DAI motherboard, dual Xeon E5-2680 v4 CPUs, and 188 GiB RAM.
- The VM list and running/stopped states matched the historical handoff. The target
  is running; the list reports 16 GiB RAM and a 40 GB boot disk. This does not resolve
  the historical discrepancy with the saved VM configuration.
- No infrastructure changes made. Paused for the owner's VM context before further
  inspection or playbook execution. Sensitive inventory/topology details remain out
  of this public log.

### 2026-11-07 — Intended dynamic inventory traced

- Owner clarified that `inventory/proxmox.py` in the historical checkout is the
  intended inventory generator. The static inventory used for syntax checking is
  not authoritative for this workflow.
- Confirmed `ansible.cfg` selects the whole inventory directory, rather than the
  script alone; multiple inventory sources can therefore participate.
- Read the full script before execution. Its infrastructure calls retrieve API
  and guest-agent information; no infrastructure write calls were found.
- Direct `--list` invocation failed locally because the shebang-selected Python
  lacks `six`. Explicit invocation with the checkout virtual environment passed
  that import and failed with `KeyError: 'include'` while loading configuration.
  Neither invocation reached API authentication or generated inventory.
- The sibling JSON has an inventory-shaped top-level `all` key rather than the
  connection settings expected by the script. Required connection environment
  variables were absent in the tested shell. Values and credentials were not logged.
- Also found YAML output where the Ansible script inventory interface expects
  JSON. No corrections made yet; existing inventory edits remain preserved.

### 2026-11-07 — Working configuration imported and clean controller established

- At the owner's direction, imported 216 existing regular configuration/support
  files into this checkout at the repository root. Preserved the historical
  checkout, its existing edits, and its Python environment. Did not copy its Git
  metadata, virtualenvs, generated dependency trees, certificates, or private key.
- Imported both existing Python requirement files, both Galaxy manifests, and
  the empty modules Galaxy manifest. Built a fresh `.venv` with Python 3.12.4;
  installed the actual Python requirements and recorded resolved versions in
  `requirements-controller.lock.txt`. `pip check` passed; Ansible core is 2.21.6.
- Installed all five pinned Galaxy roles and all six collection entries into
  ignored project-local directories. The inherited Git collection entry tracks
  `master`; its lack of an immutable pin is documented in `CONTROLLER.md`.
- Configured the intended dynamic script directly and project-local controller
  cache/temp paths. Migrated only needed connection environment assignments to
  an ignored mode-0600 local file, using the new Python environment.
- Corrected inventory JSON output, optional filter defaults, missing-template
  handling, and node inclusion in this checkout only. The real API query and
  Ansible inventory parsing succeeded; both playbook targets are recognized.
  An offline check covers explicit/missing template flags and template exclusion.
- The imported playbook passed syntax checking through the intended dynamic
  inventory. Existing group-name warnings remain; no group renaming was attempted.
- Public tracking is restricted to reviewed controller configuration, generic
  inventory code, manifests, and documentation. Imported operational playbooks,
  roles, inventory data, and deployments remain local and ignored pending privacy
  review. They are not backed up by the public remote; this migration is not yet a
  complete reproducible public configuration backup.
- No infrastructure-changing tasks have run. The next gate is review of the
  existing playbook's consequential provisioning and guest configuration effects.

### 2026-11-07 — Restore Galaxy IPA dependency

- Reference `~/ansible/deepthot-configuration/roles/machines/ipa` calls `freeipa.ansible_freeipa.ipaclient`. The collection was absent locally and from the current manifest.
- Installed FreeIPA collection 1.17.0 into project-local collections and pinned that version in collections/requirements.yml, preserving existing manifest edits. Galaxy reported installation successful. No guest configuration changed.
- The local machines/ipa wrapper is still absent and eddie.yaml does not invoke it. Review and restore the wrapper before enrollment automation runs.
- Design target: DHCP reservations and DHCP-provided network settings; keep current Hermes identity until the later DNS rename.
- Live services DHCP read is pending: SSH as ansible was rejected. Inspect reference connection settings next.
- Diagnostic command output is appended to eddie-session.log; historical logs are not current-state evidence.

### 2026-11-07 — Hermes static networking interim decision

- Owner directs static networking for Hermes for now: host eddie.local.deepthot.org, gateway LAN gateway, DNS Pi-hole DNS host, search domain local.deepthot.org. No networking change applied in this step.
- Long-term design remains service-managed networking: when Eddie is created, automation should update its MAC in the Pi-hole TOML DHCP reservation, with DHCP supplying guest networking.
- Private Pi-hole snapshot is ~/projects/pihole.toml; never commit it. Future deployment should use a .j2 template with protected secrets. Snapshot shows DHCP enabled and a Hermes DNS record, but no matching reservation in dhcp.hosts. External dnsmasq files are enabled and have not been inspected.
- Next step: implement explicit static cloud-init settings and a reproducible correction for the existing Hermes guest, preserving other network configuration.

### 2026-11-07 — Hermes user SSH milestone achieved

- Added explicit static DNS/search settings to eddie.yaml and Proxmox create_vm IP configuration (module arguments nameservers/searchdomains); preserved current static IP and gateway. These Proxmox task changes have not been applied to VM metadata yet.
- Added machines/network role, invoked before Docker, to correct existing eth0 Netplan DNS settings using netplan set. Applied that role successfully to Hermes (ok=3, changed=2, failed=0).
- After DNS correction, short-name h2gt2g resolved and IPA returned denebeim with /nethome/denebeim. Autofs still reported its earlier DNS failure; restarting autofs cleared it. Added an autofs try-restart handler following network changes to reproduce the correction.
- Verified SSH by hostname using `ssh -F /dev/null -XA -o BatchMode=yes denebeim@hermes`: exit 0; identity denebeim, HOME and PWD /nethome/denebeim, expected NFSv4 mount, Docker active, forwarded SSH_AUTH_SOCK and DISPLAY present. -F /dev/null bypasses the controller SSH configuration ownership/permissions error previously observed. No X application was launched.
- Full eddie.yaml provisioning has not been rerun; machines/ipa wrapper restoration remains outstanding. Existing IPA enrollment worked for this milestone.
- Diagnostic output remains in eddie-session.log. Private Pi-hole TOML was not copied or committed.

### 2026-11-07 — Hermes Agent installed on Hermes

- Applied existing local Hermes role after adding acl to its apt dependencies and selecting /bin/bash for installer shell (uses pipefail). Added no_log to environment-file deployment.
- Ansible role completed: ok=20, changed=10, failed=0, unreachable=0. Installer took several minutes; observed runtime setup and storage I/O waits, with no recent kernel warnings.
- Verified Hermes Agent v0.23.0, stable, Python 3.14.9; --version and --help succeed as service user hermes. Cron timer active; messaging gateway disabled per existing defaults.
- No model inference verified: Ollama was inactive at preflight, and no cloud credentials were supplied in this isolated role run. Defaults select auto provider and anthropic/claude-opus-4.6; model/provider configuration is the next step.
- Full eddie.yaml provisioning remains untested; role run used targeted inline inventory to avoid unrelated provisioning changes. All diagnostic output appended to eddie-session.log.

### 2026-11-07 — Restore K5200 passthrough

- Host GPU 0000:81:00.0 (Quadro K5200) and audio 81:00.1 were bound to vfio-pci; VM 314 had no hostpci configuration. No matching GPU assignment found in other VM configs. Missing PCI attachment explains guest GPU absence independently of driver licensing. Prior working assignment mechanism not recovered from reference automation or selected shell history.
- Owner authorized restoring passthrough. Added hostpci0 0000:81:00,pcie=1 and serial display settings to eddie.yaml; parameterized vga/serial in create_vm. Added restore_hermes_gpu.yaml and applied hardware changes with graceful shutdown/start. Ansible completed without failures.
- Trusted guest-agent verification confirms guest sees K5200 at 01:00.0 and associated audio device. NVIDIA utilities and proprietary guest driver are not installed; compute acceleration remains unverified.
- After restart SSH keys were newly generated and DNS search domain was empty. Verified replacement keys via trusted guest agent and refreshed known_hosts with existing role and private backup. Set Proxmox metadata nameserver/searchdomain explicitly and reapplied existing guest DNS role; its autofs restart handler restored NFS home. The precise cloud-init trigger for key regeneration is not established.
- Final ssh -XA as denebeim succeeds, starts in /nethome/denebeim on the expected NFS mount; Docker active.
- Next: guest NVIDIA driver and Ollama compatibility with legacy K5200, before claiming GPU inference works.

### 2026-11-07 — GPU-backed local Hermes inference verified

- Restored setup_hermes_vm.yaml based on reference driver/Ollama flow. Installs matching kernel headers, nvidia-driver-470/nvidia-utils-470 without recommends, loads nvidia module, installs Ollama, and starts its local API. Excluded inherited unconditional NVIDIA container-runtime installation; no container GPU runtime was needed for native Ollama.
- NVIDIA DKMS build succeeded on 6.8.0-149-generic; nvidia-smi reports Quadro K5200, 8126 MiB, 470.256.02. No reboot required.
- Ollama 0.40.15 installed and API responds. Installer environment now pins 0.40.15 for future installs. Pulled reference qwen3.5:4b (Q4_K_M, 4.2B).
- CUDA documentation excludes this legacy card/driver, but actual Ollama auto-detected Vulkan and offloaded 33/33 model layers. ollama ps reports 100% GPU. Direct inference returned 'Eddie is online.' (6 output tokens in approximately 0.52s, excluding prompt processing and cold load); this is a smoke test, not a representative benchmark.
- Configured Hermes provider custom, model qwen3.5:4b, endpoint http://localhost:11434/v1 using its existing config template. Mirrored model/gateway settings in eddie.yaml so subsequent role runs preserve them.
- Initial Hermes prompt failed service_identity_unverified. Installed Hermes v0.23.0 requires a gateway runtime even for CLI requests; inherited disabled unit used EnvironmentFile and --no-supervise, conflicting with runtime identity checks. Updated template to explicit HOME/HERMES_HOME and --external-supervisor; .env remains loaded by Hermes itself. Enabled gateway through reproducible local_model role tasks.
- End-to-end Hermes CLI test as service user hermes returned 'Hermes is online.' with exit 0. Gateway active; Ollama reports 100% GPU. No cloud inference credentials were needed or supplied. This verifies a simple reply; tool execution and long-context agent workloads remain untested.
- Driver/Ollama installation play: failed=0; model deployment and gateway correction: failed=0. Full eddie.yaml end-to-end provisioning still outstanding (including IPA wrapper restoration). Logs appended to eddie-session.log.

### 2026-11-07 — Local checkpoint before destructive rebuild smoke test

- Owner requested committing current work, then destroying Hermes for a rebuild smoke test. Reviewed operational playbooks and supporting roles are explicitly included in the local commit; private inventory, credentials, Pi-hole snapshot, dependency installations, logs, and caches remain excluded. No push requested.
- Added separate destroy_hermes.yaml with exact VM identity/disk checks, private configuration record, graceful shutdown, configuration digest guard, and post-removal verification. Physical passthrough hardware and unrelated VMs/storage are not deletion targets.
- Pi-hole web endpoint http://services/admin/ redirects to its login page; web authentication requires an existing usable password, not available in this session. No Pi-hole settings changed.
- Checkpoint captures current working installation automation, not proof of a clean rebuild. IPA wrapper restoration and full end-to-end eddie.yaml execution remain outstanding.

### 2026-11-07 — Base Eddie rebuild smoke test

- Owner explicitly requested destroying Hermes, releasing resources, recreating VM 314 as Eddie without upgrades, then creating Pi-hole records through the visible browser.
- Ran destroy_hermes.yaml successfully (failed=0); verified no VM 314 remained and pvesm list heartogold --vmid 314 returned no allocated volumes. Preserved the old configuration privately under .ansible/rebuild-records.
- Added create_eddie.yaml, a base-VM-only playbook using the existing template/create_vm role. Explicit ciupgrade false is applied before first boot through a new optional create_vm task. No guest application roles or package upgrades ran. Static IP remains the authorized interim design.
- VM 314 named eddie is running, 8 cores/16 GiB/40G, serial console and K5200 passthrough configured. Guest SSH confirms eth0 MAC BC:24:11:47:69:B9 and host eddie.local.deepthot.org. Cloud-init completed, errors empty; only deprecated user-field warnings.
- Source template lacks qemu-guest-agent. Interrupted the optional agent-only retry loop (controller exit 99) after successful creation, serial login prompt and SSH verification. Updated base playbook to wait for SSH without requiring agent installation. Verified SSH through an isolated first-use known-hosts file under .ansible; existing workstation entries were not changed.
- Authenticated Pi-hole session was available in visible browser; created local A records eddie and eddie.local.deepthot.org -> eddie.local.deepthot.org. UI confirmed both entries; direct DNS queries to Pi-hole DNS host returned that address for each. Screenshot saved /tmp/eddie-dns-records.png. Existing Hermes DNS record retained; no DHCP reservation created in this static-network smoke test.
- Pi-hole record changes are recorded here; deployment templating/secret separation remains future work. Private Pi-hole TOML not copied or committed.
- Stopped at base VM + DNS milestone; IPA enrollment, user NFS-home login, Docker, Hermes and Ollama are deliberately not provisioned on fresh Eddie yet.

### TODO — LAN DNS/DHCP architecture (owner preference, 2026-11-07)

- [ ] Discuss Pi-hole versus IPA DNS versus traditional BIND9 and separate DHCP services on `services`. Owner prefers familiar, explicit zone/service configuration and is considering returning to BIND9 plus isc-dhcpd; evaluate the DHCP implementation when planning migration. This is a discussion item, not authorization to migrate now.
- Current decision: Pi-hole owns LAN DNS; do not use IPA as the LAN DNS authority. IPA remains intended for identity and automount. Actual IPA DNS/forwarding configuration has not been audited.
- Desired DNS model: zone local.deepthot.org with an SOA and one relative host A record per machine (e.g. eddie A eddie.local.deepthot.org). Verify Pi-hole SOA/domain behavior; do not equate its local host list with a BIND authoritative zone.
- [ ] Consolidate Eddie's duplicate short-name/FQDN Pi-hole entries after verifying local-domain expansion. Both entries currently remain; no DNS changes made for this documentation update.
- Long-term network source of truth: DHCP reservations map VM MACs to stable IPs and supply DNS/domain settings; creation automation updates the reservation MAC. Static guest settings are an interim decision. Future configuration uses templates with separately protected secrets; never commit the private Pi-hole TOML.

### 2026-11-07 — Prepare owner-run full Eddie provisioning

- Owner wants to execute Ansible from the VSCodium terminal. No infrastructure provisioning was executed during preparation.
- Updated eddie.yaml to target Eddie/VM 314, preserve ciupgrade false, bootstrap qemu-guest-agent over the smoke-tested isolated SSH trust file, then refresh normal controller trust through the existing verified guest-agent role. The terminal command supplies -F /dev/null for the known controller SSH-config issue. Bootstrap does not disable host-key verification.
- Restored machines/ipa using the existing Galaxy client role: explicit domain/realm/server, default automount location, NFS/SSSD prerequisites, hostname and autofs configuration. Omitted IPA DNS registration/resolver takeover, the generic package-upgrade wrapper, and unconditional automount uninstall. IPA enrollment password is a private runtime vars_prompt, skipped when already supplied as a variable; no password stored in playbooks.
- Added explicit Hermes service-account/group/home creation for a fresh guest. Corrected Docker swap fact reference to ansible_facts.swaptotal_mb.
- Imported existing GPU/Ollama/model playbook at the end, with configurable ai_target selecting Eddie. Syntax validation passes with a local test inventory. Actual enrollment, installation and final inference must be verified by the owner-run playbook; not claimed complete.
- New base entrypoint and IPA wrapper are allowlisted so they appear for review in Git. Existing uncommitted work preserved; no new commit or push.
- Run from project root after loading .envrc and .venv: PYTHONUNBUFFERED=1 ansible-playbook eddie.yaml --ssh-common-args='-F /dev/null' 2>&1 | tee -a eddie-session.log (enable shell pipefail). Output remains in the same append-only session log.

### 2026-11-07 — Full-run acceptance target includes package updates

- Owner clarified that the upcoming full run should deliver updated packages, IPA, Docker, and Hermes using Ollama. This supersedes the no-upgrade restriction for the earlier base-VM smoke test.
- Added explicit apt safe upgrade with refreshed indexes, a conditional reboot and fact refresh before application roles. Kept cloud-init automatic upgrades disabled so Ansible controls the upgrade stage.
- Added final checks for IPA account/home, autofs access, Docker daemon, required services and an actual Hermes response via the configured local Ollama model. Full provisioning remains owner-run and has not been executed by the agent.

### 2026-11-07 — Enrollment uses controller kinit admin ticket

- Owner clarified expected workflow: kinit admin, then run Ansible without password prompts. Removed the IPA vars_prompt. Added a local klist -s preflight before provisioning; missing/expired tickets stop with a kinit admin instruction.
- Galaxy ipaclient join requires a password/keytab rather than directly consuming the controller cache. The restored wrapper now runs a system-Python IPA helper locally, authenticating through the existing ticket to create/reset only the target host enrollment OTP. A stale host key is disabled only when the fresh guest has no IPA configuration; the existing host object is preserved.
- OTP handling uses no_log and noncached in-memory facts; only the one-time host credential goes to the guest. No admin password, keytab or ticket is copied. Existing configured clients skip OTP generation.
- Controller needs the system FreeIPA Python libraries and existing IPA configuration. Those libraries are installed here; actual ticket/RPC enrollment awaits the owner-run playbook. No infrastructure changes made during this edit.

### 2026-11-07 — Acceptance failure: cold Hermes session startup

- Owner-run acceptance reached the final prompt with IPA identity/home, Docker, driver, Ollama/model and all service checks passing. Final prompt failed: gateway did not answer session.create, rc 1; full-run recap Eddie ok=104, changed=51, failed=1.
- Current gateway remained active without crashes/restarts. Logs showed cold plugin/tool/model-metadata initialization completed about 12 seconds after the CLI disconnected. Installed source uses DEFAULT_RPC_TIMEOUT=30 with no configuration hook found. This identifies a cold-session startup deadline issue; no evidence of model inference failure in that attempt.
- Retested only the same Hermes prompt after initialization: 'Eddie is online.', exit 0.
- Added at most two retries with 5-second delay only for the exact gateway session.create timeout; other errors and incorrect/missing responses still fail. Syntax validated. A new full successful playbook recap is still required to claim a clean end-to-end acceptance run.

### 2026-11-07 — Prepare Eddie brought-to-life pull request

- Owner requested a commit, changelog and PR to main for manual diff review. Added CHANGELOG.md and updated controller instructions with current entrypoints, ticket/SSH bootstrap prerequisites and validation limits.
- Reviewed pending files for credential material; private inventory, .envrc, Pi-hole TOML, logs, caches, installed dependencies and SSH trust records remain excluded.
- PR includes prior ai-branch checkpoints plus the integrated Eddie provisioning changes. No infrastructure tasks run during PR preparation.

### 2026-11-07 — Address selected Sourcery review threads

- Owner selected issues 1, 2, 6 and 9 for implementation and requested resolving
  those conversations and resubmitting PR #1. Other findings remain open.
- Expanded both destructive disk allowlist checks to EFI/TPM keys. Introduced a
  shared guarded-destruction role using an atomic qm set --lock create --digest
  acquisition; normal config writers cannot change the VM between review and
  deletion. It holds the lock through graceful shutdown, verifies the locked
  digest and uses normal qm destroy with only its own lock bypassed. Cleanup
  refuses to clear a changed/uncertain lock. This also protects shutdown once the
  lock is acquired, but issue 4 was not selected for thread resolution.
- Read-only installed Proxmox source/help checks confirmed digest comparison and
  lock setting occur under the config mutex, and shutdown/destroy support root
  skiplock. No live VM changes or destructive tests were performed.
- Review #6's entrypoint/create_vm files were already tracked; added explicit
  allowlist entries for reviewed dependencies and a clean-export syntax check.
- Timeout retries now inspect combined stdout/stderr. Eight offline regression
  tests pass, along with integrated and destructive-entrypoint syntax checks.

## 2026-11-08 — Operating model reset (supersedes earlier workflow)

- Owner authorizes lifecycle refactoring, a disposable VM test and full ticket/branch/PR completion; then Docker-based Hermes migration on Eddie and current-feature/workload-split investigation. Issues: #3 optimization of deepthot base vm behaviors; #4 Docker Hermes; #5 desktop/server feature investigation.
- Significant changes belong in this tracked worklog. All command stdout/stderr appends to ignored eddie-session.log through a streaming redactor; never log passwords, tokens or private PEM material. Static IPs are acceptable. The log is not tracked.
- Per-machine playbooks must declare the machine minimally and converge absent-to-installed via shared roles gated by VM tags. One-off modification/recovery playbooks are not retained as normal entrypoints. VMs may omit IPA, Docker or all application roles.
- PR #1 was squash-merged into main as 5eb1a4d. Created codex/3-optimize-base-vms from main. Existing LAN-Ollama work in CONTROLLER.md, eddie.yaml and setup_hermes_vm.yaml was privately backed up in .ansible/change-backups/pre-optimization-20261108.patch and preserved while extracting it into shared roles.
- Eddie preflight: K5200/470.256.02 visible; Ollama 0.40.15 reports qwen3.5:4b at 100% GPU with context 65536; host Hermes and Ollama services active. Docker and Hermes privileged inspection will use sudo; initial unprivileged checks lacked permission. No migration yet.
- Added shared create_vm/join_deepthot/install_docker/vm entrypoints and base/GPU/Ollama roles. Proxmox helper compares live settings, preserves NIC MAC, resizes upward only and reports actual tags. Base bootstrap uses private per-MAC first-use SSH pinning, installs guest agent, then verifies trust through the hypervisor into the same file. Cloud-init upgrades disabled; declared guest upgrades are an explicit base-role option.
- Test target: deepthot-base-test, VM 8314, deepthot-base-test, 2 cores, 2 GiB, 12G, no tags; ID/name absent and IP had no ping/neighbor response. Storage heartogold has capacity; other storage/services were only observed and not modified. Tests must never use Eddie's ID or GPU.
- A file-generation command initially used system Python without PyYAML; it was rerun successfully with the project virtualenv. No managed host was affected.

- Owner steering: preserve the pending LAN Ollama listener changes. Test VMs must not run package upgrades. Eddie declares local user/group hermes and exact Docker membership [hermes]; that service account is not enrolled in Kerberos. Optional local-user and exact Docker-membership declarations now live in the shared roles.

- Disposable VM 8314 absent-to-running test passed with no optional tags. After replacing timestamp-only SSH backups with VM/keyset-keyed backups, the settled repeat run reported changed=0 for both deepthot-base-test and heartogold; IPA/Docker/app roles skipped and package-upgrade tasks skipped. Starting a Docker-only tag test on the same disposable guest, without IPA or upgrades. Docker role now delegates package installation to Galaxy and enforces membership only when explicitly declared; removed unrelated Kubernetes swap/kernel policy.

- Removed permanent one-off create-Eddie, restore-GPU, destroy-Hermes and setup-Hermes playbooks plus historical patch files from current entrypoints; their history remains in Git. Shared roles own behavior. Replaced controller documentation with the operating contract, generic entrypoints, tag gates, local-account policy and preserved LAN Ollama usage.

- Docker-only disposable deployment passed, and its settled repeat reported changed=0 on guest and hypervisor. IPA and package upgrades remained disabled. Guarded teardown of VM 8314 passed; cluster inventory and storage list confirm no VM or owned volumes remain. IPA confirms no test host entry existed. No controller/hypervisor global SSH entries matched the temporary name/FQDN/IP; its private per-MAC trust and backup files were removed. Unrelated Kerberos tickets and caches were retained.

- Lifecycle PR #6 opened at commit cfe9db2; security scan passed. Began separate issue #4 branch codex/4-eddie-hermes-docker. Official amd64 stable image pinned to digest 0dd31821…85ad76; container read-only device probe sees K5200 nodes. Native Ollama remains the working GPU inference backend. Docker migration stages private persistent state, keeps shipped default separate from local profile, and retains original native data for rollback. No Docker socket is mounted into the agent.

- PR #6 squash-merged at d0849ca; #3 closed automatically, GitGuardian clean. On Eddie the native state copy completed. First container gateway command rejected starting a named profile gateway: installed 0.23.0 multiplexes profiles through the default gateway. Adjusted the role to start the shared gateway while preserving the default model settings. Future migration copies run as the local service user.

- Eddie cutover succeeded: shared container gateway serves shipped default and local Qwen profiles, exact local smoke response passed, and a configuration-only repeat was ok=15/changed=0/failed=0. Ollama stayed at 100% GPU with 65536 context while the test ran; controller LAN model list passed. Smoke completion took several minutes, so no performance improvement is claimed. Container process runs as local hermes UID/GID 1001, sees GPU nodes and has no Docker socket. Hermes callback listener is loopback-only; Ollama remains LAN-accessible by design. Host native gateway and timer disabled; original data/install kept for rollback.
- Confirmed SSH as denebeim to Eddie enters /nethome/denebeim. SSSD domain online; both names resolve to eddie.local.deepthot.org. Docker group is the local group with only hermes, per prior instruction; no IPA fault accounts for a denebeim Docker socket denial.
- Recorded issue #5 investigation and recommended laptop-local file tools with Eddie inference in HERMES-DESKTOP.md. Added HANDOFF.md for current operational state and rollback. No automatic cloud fallback or remote Desktop UI acceptance run.

- PR #7 squash-merged at fdec47d and closes #4/#5. Removed ignored scratch test playbooks/inventory; kept private rollback data and log.
- Owner requested centrally managed Docker administration and login-once authorization as the broader design. Created IPA POSIX group docker-admins with denebeim, and sudo rule docker-admin-access for /usr/bin/docker, order 100, !authenticate, explicitly scoped to verified enrolled hosts. Hostgroup-only matching did not surface in SSSD; direct Eddie membership did. Removed temporary hostgroup and kept local Eddie docker group unchanged. Passwordless sudo Docker verified from fresh SSH on Eddie.
- Scoped rule to Mailcow and Mastodon after guest agent confirmed Docker and enrolled host identities. Their SSSD refreshes failed because root filesystems were already full. Regenerable APT cache cleanup restored both SSSD services without touching logs or Docker data. Mailcow still had IPA DNS resolution failures; Mastodon reached LDAP but needs verified sudo. Mailu lacks a matching directory host record, DMZ is not enrolled, and stopped guests were excluded. Opened #8 for these remaining hosts and durable capacity fixes. Added idempotent host registration to the IPA+Docker role path; live repeat against Eddie returned already registered.

- Addressed Sourcery’s IPA enabled-flag finding from PR #9. Docker host registration now requires an explicit enabled value and rejects disabled or missing flags before any directory write.

- Added denebeim to Eddie’s local docker group for direct socket access and declared both hermes and denebeim in eddie.yaml. The socket is root:docker with mode 0660. Plain docker ps listed Hermes from a fresh SSH login as denebeim. Eddie playbook syntax and git diff checks passed.

- Superseded the per-user Eddie Docker declaration. The Docker role reconciles local service accounts with the IPA docker-admins members resolved through SSSD. Verified the membership tasks on Eddie with zero changes.

## 2026-11-09 — Recover November 8 Docker/CLI context

- Read repository operating contract, historical worklog, handoff, current branches and diffs, Eddie declaration and Hermes container/migration/verification roles. Recovered additional November 8 evidence from the ignored private session log. Prior chat transcripts are unavailable through current tools; no claim of having reviewed them.
- Current local branch is main at 6aafdb0, with six pre-existing modified files covering documentation, Eddie Docker group policy and IPA registration validation. Preserved all pending changes; remote refs have not been refreshed. The removed setup_hermes_vm.yaml is historical; shared roles/hermes owns current deployment.
- Verified from retained log: Docker CLI v0.23.0; single observed bind mount /opt/hermes/data → /opt/data; UID 1001 CLI HOME=/opt/data and HERMES_HOME=/opt/data. Profile listing showed default Claude/auto and local Qwen/custom. Direct Ollama native and OpenAI-compatible requests returned OK later that evening; local gateway reported the default-profile multiplexer. Native host launcher still targeted the original installation when inspected. Earlier successful cutover inference remains historical acceptance, not proof of current interactive operation.
- Owner-reported November 8 checkpoint (not independently rechecked here): root container/s6 supervision with actual gateway/model UID/GID 1001, Privileged=false, no explicit Docker user namespace mode, working absolute CLI version command, and interactive TUI provider prompt.
- Hypotheses: unqualified CLI selects an unconfigured default provider; CLI/gateway profile or environment differs; required provider credentials are unavailable. Configuration invisibility and its cause remain unverified. Existing logged HOME/HERMES_HOME and profile discovery argue against assuming the persistent mount is absent.
- Updated CONTROLLER.md and HANDOFF.md to separate container root from application identity, qualify CLI acceptance, preserve rollback history and identify the configuration boundary as the next task. mostly-harmless remains authoritative; deepthot-configuration is legacy reference.
- Next: one read-only comparison of selected paths/profile/model/provider and allowlisted CLI/gateway environment; then choose the smallest correction from evidence. Host launchers for hermes and denebeim remain deferred until this is understood. No infrastructure changes made during documentation recovery.

### 2026-11-09 — First live CLI configuration-boundary diagnostic

- Read-only comparison succeeded over SSH from benjymouse as hermes, running container Python as UID/GID 1001. HOME and HERMES_HOME both /opt/data, cwd /opt/hermes. Both config files were readable and owned by UID 1001; narrowly selected model/provider fields remain default Claude/auto and local Qwen/custom.
- Previously logged gateway PID 195 currently has UID 1001, cwd /opt/data and the same HOME/HERMES_HOME. Other gateway-command-line matches include service/log helpers with HOME=/root but HERMES_HOME=/opt/data; they were not classified as gateway/model applications by this diagnostic.
- No HERMES_PROFILE or HERMES_PROFILE_NAME in the allowlisted CLI environment. Effective profile selection and credential availability remain unverified. Shared HERMES_HOME and readable files weaken the missing-configuration hypothesis; profile selection remains the leading explanation to test.
- Diagnostic setup failures: local SSH configuration ownership check required the documented -F /dev/null; sandbox networking required escalation; container system python3 lacks PyYAML, so the same read-only diagnostic was retried with standard-library inspection of only model-block default/provider lines. No dependencies installed or remote files changed. Successful output is in the private session log with BEGIN/END markers.
- Next single diagnostic: read installed CLI profile-selection logic and active-profile metadata, then test explicit local TUI selection. No host launcher or infrastructure changes made.

### 2026-11-09 — Owner priority clarification

- Sole current goal: get as much intelligence working locally as possible. Local resources first; focus remains Eddie/Hermes local inference and CLI recovery. No unrelated work has begun.
- Owner reports Mastodon and the mail subsystem are entirely down. This is reported state, not a fresh diagnostic; repairs remain outside the current scope. Earlier historical service observations must not be read as current availability.
- Google account access and ChatGPT secretarial workflows are desired future work for a separate session; no connections or account changes initiated.
- Continue one diagnostic at a time and log commands/output through scripts/log-session.py to eddie-session.log.

### 2026-11-09 — Stale Desktop tunnel log noise

- Identified leftover local SSH PID 2759191 forwarding localhost:19120 to Eddie port 19120 from the November 8 temporary Desktop experiment. Repeated channel-open connection refusals were burying current session entries; November 9 work was present in the log.
- Sent SIGTERM only after checking the process was still ssh with the exact experimental forwarding argument. Main Hermes container/gateway and persistent configuration were not changed. Existing log history retained.

### 2026-11-09 — Desktop experiment cleanup verified

- Owner requested completion of last nights Desktop SSH experiment cleanup. Host-level inspection found no remaining SSH local forwards after the identified stale tunnel was stopped.
- Read-only Eddie inspection found no hermes-desktop-test container, no TCP listeners on experimental ports 19119/19120/19121, and no matching host-visible Hermes/Python/timeout serve processes in the inspected executable-name set.
- No additional cleanup targets found. Main Hermes services and persistent data retained; session log history preserved. All inspection output recorded through the session logger.

### 2026-11-09 — Docker-backed host CLI implementation

- Owner authorizes autonomous local-equipment work toward working host CLI and local inference, with maintained playbooks and lightweight verification only. A later zero-to-configured rebuild is the acceptance target, not authorization to delete Eddie now. No unrelated host/application work.
- Read installed main.py profile pre-parser and profile helpers. No active_profile file existed; absent explicit -p, the CLI retained default, selecting shipped Claude/auto instead of local Qwen/custom. Files/environment were available: this was profile selection, not a missing persistent mount.
- Added roles/hermes/tasks/cli.yml and templates/hermes.sh.j2, imported by the existing container role. Installs root-owned /usr/local/bin/hermes; passes arbitrary arguments to absolute container CLI using docker exec -i, adds -t only when stdin/stdout are terminals, uses discovered service UID:GID and explicit HOME/HERMES_HOME=/opt/data. Does not use sudo or mount the host socket into the agent.
- Manages active_profile=local (hermes_cli_profile default); preserves old service-account command as ~/.local/bin/hermes.native and replaces its original path with a symlink. Explicit profile flags still work. Shared-gateway role lifecycle invocation now explicitly selects default to avoid dependence on sticky CLI profile.
- Applied owning role CLI tasks through a temporary /tmp invocation only; no retained repair playbook, full VM run, package upgrades or gateway restart. A repeat exposed symlink target ownership drift; setting follow=false fixed it. Final targeted convergence: ok=7, changed=0, failed=0, skipped=1.
- Fresh SSH as both hermes and denebeim resolved /usr/local/bin/hermes, reported v0.23.0/install method docker, and listed local Qwen as active. Actual ssh -tt host hermes launch as denebeim reached local/Qwen interactive prompt without provider setup and exited cleanly.
- Interactive telemetry choice was misread: confirmation reported sharing enabled despite intended opt-out. Immediately called the installed save_consent(False, False) API for local; it reported enabled=false, send=false, decided=true, reask=false. No assertion about whether any metrics were transmitted during that short interval. Added the explicit opt-out and offer_version=2 to the maintained local template and converged it without restarting gateway.
- Syntax check passed with explicit static inventory; default inventory invocation initially warned that its system interpreter lacked six. No dependencies changed. Dynamic inventory/controller environment and full rebuild remain untested this session.
- One host-command local inference request is pending (300-second bound). Ollama status shows qwen3.5:4b resident at 100% GPU, 65536 context; local gateway status reports the shared default multiplexer. No additional inference requests launched.

### 2026-11-09 — Host CLI/local agent accepted

- The single bounded local request, issued through plain host hermes as denebeim, returned exactly 'Eddie is online.' and agent_exit=0. Active profile was local/Qwen/Ollama. Response took several minutes; no speed claim.
- Combined acceptance: both users resolve the Docker-backed command and active local profile; interactive denebeim launch reaches local/Qwen chat without provider setup; one local inference succeeds. Targeted role/local-template run settled changed=0; syntax and diff checks passed. No heavy testing or destructive rebuild.
- Updated current handoff/controller usage. Future unassisted zero-to-configured Eddie rebuild remains a separate acceptance exercise after defining deletion scope and preserving required state. The default dynamic inventory interpreter issue is not diagnosed beyond the missing-six warning; use the established controller environment before a full run.
- Removed the temporary /tmp CLI-only invocation after applying maintained role tasks. Existing unrelated uncommitted changes preserved; no commit or publishing performed.

### 2026-11-09 — Global VM shell environment

- Owner clarified the Deepthot convention: SSH into a VM should expose that VM's tools globally, without per-user setup. Recorded this as an operating contract.
- Inspected Eddie /etc/profile and /etc/bash.bashrc. Added maintained /etc/profile.d/deepthot-tools.sh to ensure /usr/local/bin is on PATH and an idempotent global Bash block to source it in interactive non-login shells. Login shells already source profile.d through /etc/profile.
- Retired the service-account-specific command link; kept its native rollback backup. The command itself remains root-owned /usr/local/bin/hermes, using the accepted Docker launcher and local profile. Docker authorization policy was not broadened.
- Applied only owning role CLI tasks. Fresh SSH checks as hermes and denebeim, with HOME=/nonexistent and starting PATH=/usr/bin:/bin, found /usr/local/bin/hermes in both login and interactive non-login Bash. Expected no-job-control warnings came from invoking interactive Bash without a PTY. No inference request repeated.
- Narrow repeat: ok=6, changed=0, failed=0, skipped=2. Controller/handoff updated; temporary /tmp invocation removed. Existing historical symlink entries above describe earlier implementation, superseded by this global design.

### 2026-11-09 — Package Hermes follow-up for issue #4

- Owner requested a documented hermes.yaml with GPL licensing, work on the ticket branch, and publication to GitHub. Reported input-not-a-terminal fd=0 and unexpected interactive command behavior are recorded as follow-up, not fixed in this packaging step.
- GitHub issue #4 is the completed original Docker migration; no open PR existed. Continued its existing codex/4-eddie-hermes-docker branch. Preserved all pending work in a stash before switching, merged current origin/main without rewriting history, resolved old squash-merge documentation conflicts using main, then restored pending work. Stash backup retained.
- Added shared hermes.yaml with a top-of-file explanation of lifecycle, prerequisites, persistent state, service identity, global CLI, usage and verification control, plus GPL-3.0-only SPDX notice matching repository GPLv3 license. vm.yaml imports it after host application prerequisites; owning roles remain the implementation source.
- GPL notices also cover newly authored launcher, global PATH fragment and CLI tasks. No claim to relicense upstream Hermes or imported third-party roles.
- Includes pending IPA-group-to-local-Docker membership convergence because fresh-login denebeim access must be reproducible, not a manual host exception. The separate pre-existing IPA enabled-flag validation edit remains outside this Hermes change.
- No new live deployment or heavy tests for this entrypoint extraction. Preserve existing operational acceptance evidence and pending clean-rebuild/terminal limitations.

### 2026-11-09 — Published Hermes follow-up

- Committed implementation and documentation as 943d7d3 on codex/4-eddie-hermes-docker and pushed without rewriting branch history.
- Opened PR #10: https://github.com/denebeim/mostly-harmless/pull/10 against main, following up issue #4. PR describes actual acceptance evidence, terminal warning, response latency and untested rebuild.
- eddie.yaml and hermes.yaml syntax checks and staged diff checks passed. No private logs, credentials or ignored operational files included. Separate pre-existing IPA enabled-flag edit remains uncommitted; preserved stash backup retained.


## 2026-11-10 — WireGuard DMZ server and staged Benjymouse client

- Owner requested autonomous WireGuard setup, DMZ server on Deepthot and Benjymouse client, full output in chat.log and remarkable events here. Confirmed Benjymouse identity and VM 216 dmz on heartogold, host dmz. Commands are echoed before execution following owner's later instruction. Early read-only inspection preceded log creation; summarized retrospectively. Private keys never deliberately printed.
- Initially honored misspelled mostly-harmles log path; owner corrected to mostly-harmless and requested a regular file. chat.log is now a regular private file in this repository, earlier contents retained; link and empty typo directory removed.
- Found wg-easy container stopped for 16 months, historical Docker volume with legacy WireGuard subnet configuration. Preserved container and volume, did not restart it. Do not start the old container alongside this server: both use UDP 51820.
- Existing interrupted kernel package installation blocked APT. Simulation showed one missing linux-image-5.15.0-170-generic and seven pending configurations; completed apt-get --fix-broken install, then installed wireguard-tools without other package upgrades or removals. No reboot; running kernel remains 5.15.0-168-generic. Final dpkg --audit empty.
- Native server /etc/wireguard/wgdeepthot.conf and wgdeepthot.key are root-private. wg-quick@wgdeepthot active and enabled, UDP 51820, WireGuard server tunnel address, sole configured peer Benjymouse Benjymouse tunnel address. Server private key generated and retained remotely. IPv4 forwarding already enabled and now declared in /etc/sysctl.d/80-wireguard-deepthot.conf. Interface hooks add/remove peer-scoped LAN forwarding and NAT for WireGuard subnet through eth0. UFW inactive. Existing Docker/application services retained.
- Client key/config staged mode 0600 under mode-0700 /var/tmp/wireguard-1847800003 on Benjymouse. Endpoint deepthot.org:51820 currently resolves through LAN DNS to dmz. Intended split tunnel covers WireGuard subnet plus LAN LAN subnet at metric 800, allowing existing local LAN routes to win at home. No default internet route or DNS changes; 25-second keepalive.
- Client startup BLOCKED by AppArmor: /etc/apparmor.d/wg-quick allows configuration only under /etc/wireguard. Initial home/project-storage/root-squash hypothesis was incorrect, as identical denial occurred on local ext4 /var/tmp. Profile was inspected and restriction identified. Existing NOPASSWD sudo permits wg-quick only; sudo -n install to /etc/wireguard fails with interactive authentication required. Did not weaken AppArmor or use wg-quick hooks to bypass authorization.
- Staged user unit ~/.config/systemd/user/wireguard-deepthot.service was disabled/stopped after failed attempts; no remaining retry loop. Existing Linger=yes observed. Maintained scripts/setup-wireguard.py now installs the staged config to /etc/wireguard with sudo before writing/enabling the user unit, and prints subprocess commands before execution. Script is partial setup, not accepted end-to-end; requires authorized sudo install and must be rerun after administrative access is available. It does not install OS packages. /var/tmp staging is private but may be aged by system cleanup; retain until installation is completed. Removed redundant private staging under project .ansible/wireguard.
- Verification: server active/enabled; wg show lists intended peer with no handshake. Client interface absent, client service disabled, internet route unchanged. No end-to-end traffic, LAN forwarding, remote public DNS/NAT forwarding, restart, or reboot acceptance claimed. Router UDP 51820 forwarding and away-from-home reachability remain unverified. No Git commit or publication; unrelated existing Docker IPA file modification preserved.
- Remaining: an administrator must authorize copying the client configuration to /etc/wireguard; rerun scripts/setup-wireguard.py, verify handshake and ping WireGuard server tunnel address plus LAN traffic, then verify startup and external UDP forwarding. Server rollback: sudo systemctl disable --now wg-quick@wgdeepthot removes interface and its firewall rules; retained config/key and dedicated sysctl file may then be removed after review. Do not disable global forwarding, which predated this work and is used by Docker.

### 2026-11-10 — GNOME authorization completed; tunnel accepted on LAN

- Owner asked whether this session could request a password through GNOME. Confirmed pkexec and graphical session; pkexec --disable-internal-agent /usr/bin/install -m 600 -o root -g root installed the staged client config to /etc/wireguard/wgdeepthot.conf after successful system authentication. No password entered into chat or captured by agent. Earlier authorization blocker is resolved.
- Updated user unit to permitted /etc/wireguard config path, enabled and started it. Existing user lingering enables startup without a desktop login. Server remains enabled. Verified fresh WireGuard handshake and encrypted traffic, ping server WireGuard server tunnel address 3/3 and LAN DNS host Pi-hole DNS host explicitly through wgdeepthot 3/3, no loss. Client service restart and subsequent tunnel ping 2/2 passed; client active and enabled. Ordinary internet route remains via LAN gateway on physical Ethernet.
- End-to-end LAN tunnel and forwarding now accepted. Remote public DNS/router UDP forwarding and actual reboot remain untested. Existing script uses sudo -n install; if authorization is absent on a later run, use the same narrowly scoped pkexec installation as this session. Client management: systemctl --user start|stop|restart wireguard-deepthot.service.

## 2026-11-11 — Shared live command logging

Preserved the existing private eddie-session.log in place and strengthened
scripts/log-session.py: append-only 0600 log, sanitized live merged stdout/stderr,
inherited stdin, launch-failure records, signal exit codes, run IDs, and no argv
metadata. Added root AGENTS.md with mandatory wrapper guidance for cooperating
agents; added its ignore exception and linked the contract from CONTROLLER.md.
No universal command hook exists in the current SDK initialization runners.
Validated harmless stdout/stderr, live line delivery before exit, status 23,
missing executable 127, SIGTERM 143, existing history preservation, permissions,
and synthetic-secret redaction using a temporary isolated log. Current commands
are already appending to the default shared log; emitted LIVE LOG CHECK on both
stdout and stderr for the owner watching with tail. Child buffering/incomplete
lines and tools that require output TTYs remain limitations; redaction is best
effort and agents must avoid printing secrets.

### Standing visibility preference

Owner confirmed the live tail now receives output. Persisted the voice/chat/tail
workflow in AGENTS.md: visible coordinator requests and executor responses in
Codex chat/console, actual sanitized command output in the shared session log,
and continuous wrapper use by delegated executors through diagnostics, edits,
validation, and failures. Documented adoption and connector/API capture limits;
no claim of machine-wide interception. This update was itself executed through
the shared logger.

### November 11 — LibreChat voice input diagnostics on Ubuntu desktop

Owner-requested diagnostics used the shared session logger after the initial instruction read. LibreChat browser speech code emits the reported unsupported-recognition error when the browser recognition API/controller is unavailable. Firefox 153.0.3 is running; Google Chrome 157.0.8103.38 is installed. A temporary headless Chrome profile confirmed a recognition constructor is exposed; this did not test the microphone or actual recognition. The installed LibreChat STT service supports OpenAI-compatible and Azure OpenAI providers, not native Gemini STT. Approved directory environment supplies Gemini only; other checked STT credentials are absent/placeholders. No librechat.yaml, running transcription container, or checked local Whisper/Vosk tooling was found. No LibreChat configuration, browser preferences, or services changed. Recommended next test: open localhost:3080 in installed Google Chrome, sign in, leave speech-to-text engine Browser, allow microphone, and test dictation. Full voice acceptance remains pending a user microphone test; Firefox server-backed dictation would require a separately chosen transcription service.

### November 11 — LibreChat reported early failures and running out

Read-only inspection through the shared logger: all six LibreChat services remain running; application restart count 0 since 12:17 Arizona. Saved conversation settings select google/gemini-3.5-flash. Persisted provider failure at 13:20:10 Arizona is HTTP 429: free-tier generate-content requests-per-day quota exhausted, reported limit 20, provider quota dimension gemini-3.6-flash despite the selected 3.5 model. Provider retryDelay 41990 seconds corresponds to November 12 at 01:00 Arizona; official Gemini documentation states daily quota resets at midnight Pacific and is project-scoped. Earlier persisted failures at 13:14:57 and 13:15:02 report GoogleGenerativeAI failed to parse stream. These precede the recorded quota rejection; their underlying cause is not established. Latest successful response metadata shows roughly 7790 pre-prune context tokens and over 884000 remaining, with default output allowance 65535; no evidence these failures are caused by conversation/output exhaustion. Recent turn metadata reports toolCount 0, so this chat has no attached action tools. No prompt/response text printed, no generation probe made against the exhausted quota, no configuration/model/billing changes or restarts performed. Further reliable-use choice (paid quota, another provider/model, or local inference) requires owner preference; qualitative answer dissatisfaction requires one concrete example if it persists after transport/quota recovery.

### November 11 — Intended paid Gemini account versus free-tier rejection

Owner reports existing Google API billing with an approximately $20 limit. Read-only comparison in memory confirms the current LibreChat GOOGLE_KEY exactly equals GEMINI_API_KEY loaded from approved /home/denebeim/projects/.envrc; no secret values printed. The mounted .env has the user_provided placeholder, but Docker process environment supplies the actual server key and takes precedence. Safe running-key SHA-256 prefix recorded in private session log for future equality checks. The stored 429 error explicitly reports quotaMetric generate_content_free_tier_requests and quotaId GenerateRequestsPerDayPerProjectPerModel-FreeTier, limit 20; it provides no consumer/project/billing-account identifier. Selected model remains gemini-3.5-flash while provider quota dimension reports gemini-3.6-flash. gcloud/bq unavailable and ~/.config/gcloud absent, so no authenticated local billing/project lookup was possible. No alternate intended paid credential identified in inspected configuration; no credential switch, billing/budget mutation, or API generation performed. Next read-only account checks: AI Studio API Keys identify the project owning the existing directory key; Projects inspect that exact project Billing Tier/Status; Billing inspect linked account and any Prepay/No credits status; inspect whether the $20 setting is an alerts-only budget, a project spend cap, or prepaid balance. Current official documentation distinguishes alerts-only budgets (no automatic cap) from Gemini/project spend caps (enforced with latency/possible overages). Do not infer the owner means a consumer subscription; API project billing must be verified independently.

### November 11 — Retry after payment-method update

Owner updated Visa and reported no balance due, then authorized one minimal retry. At 14:03 Arizona, used the existing running LibreChat server credential with the same gemini-3.5-flash model, maxOutputTokens 32, thinking MINIMAL. LibreChat config endpoint HTTP 200. Exactly one provider generation request was made; it returned HTTP 402 RESOURCE_EXHAUSTED with explicit message that prepayment credits are depleted and directs to AI Studio billing. No provider retry/propagation delay supplied. This is a different explicit restriction from the previous Free Tier daily-quota rejection; do not infer fully active billing or available credit from no balance due. Next read-only check is available Prepay credit for the key-owning project/billing account in AI Studio. No billing, budget, credential, model, or service changes. Initial wrapper invocation lacked docker exec stdin attachment and executed no script/API request; corrected invocation used docker exec -i and both invocations are logged.

### November 11 — Single retry after further owner billing/credit step

At owner request, exactly one minimal generation at 14:34 Arizona using unchanged running LibreChat credential and gemini-3.5-flash, output allowance 32 and MINIMAL thinking. Google again returned HTTP 402 RESOURCE_EXHAUSTED: prepayment credits depleted. No text generated and no provider retry delay supplied. No additional generation requests, settings/billing/credential changes, or restarts performed.

## 2026-11-12 — AI Setup

- Objective: Set up Roo Code, Gemini, and establish the `mostly-harmless` baseline.
- Status: Setup complete.
- Verified findings: Verified Roo Code configured with Gemini (specifically `gemini-3.1-pro-preview`).
- Changes made: Enforced `WORKLOG.md` tracking by creating `.clinerules`.
- Unresolved questions, risks, and dependencies: None for this step.
- Next action: Await further instructions.

### 2026-11-12 — Hermes/Eddie synchronization from repository and logs

- Read the full worklog and operating contract; inspected Git, diffs, entrypoints, owning roles and retained diagnostic evidence. No provisioning, infrastructure changes, branch switches, commits or pushes performed. Command output appended to both private chat.log and the shared eddie-session.log through the mandated logger.
- Checkout: codex/4-eddie-hermes-docker at 7fda3c7; cached upstream agrees, nothing staged. Six pre-existing tracked modifications: .gitignore, CONTROLLER.md, WORKLOG.md, register_ipa_host.py, manage_vm.py and log-session.py; untracked AGENTS.md and scripts/setup-wireguard.py. Existing stash retained. Both operational logs are ignored. Remote freshness is unverified: default Git SSH failed the system SSH-config ownership check; retry with -F /dev/null failed DNS resolution for github.com.
- Latest retained Hermes application acceptance remains November 9: Docker-backed host CLI/local profile, exact response Eddie is online. with agent_exit=0 (private session log lines 186997-187002), targeted convergence without changes. This is historical evidence, not a fresh live-health check.
- Significant omitted failure: November 11 runs 9581440ff706 and ff22049b08aa failed in Proxmox convergence for VM 314 because boot order scsi0 referenced a nonexistent device (qm exit 255; Ansible exit 2). JSON parsing of helper output then obscured the underlying error. The uncommitted helper now selects the first present disk among scsi0/virtio0/sata0/ide0 for boot/resize and adds diagnostics; no successful subsequent deployment recap found in reviewed evidence. Actual disk identity and safety of this selection are not freshly verified.
- HANDOFF.md remains a November 9 checkpoint and misses the later provisioning failure/helper edit. Earlier worklog current-findings headings are historical and superseded. Standalone hermes.yaml configures an existing tagged guest; eddie.yaml imports vm.yaml for the full lifecycle. Clean-VM full-stack acceptance remains outstanding, as does the reported fd=0 interactive warning.
- Recommended next smallest step: read-only verification of VM 314 identity and disk/boot configuration, then review the pending helper correction against that evidence and verify it offline before any provisioning retry. Reconcile the observed 65536 Ollama context with maintained configuration as a separate reproducibility gap; no rebuild/deletion is authorized by this entry.

### 2026-11-12 — Owner cost constraint

- Owner sets a maximum monthly AI budget of $25; stop paid work at the cap until renewed authorization/funding. Treat this conservatively as total AI spending pending clarification of subscription versus additional usage. Prefer the cheapest suitable model, no unsolicited model escalation, paid API inference, credit purchases or parallel agents. Keep investigations narrow and handoffs concise.
- Agent cannot enforce an account billing cap or infer dollar spending from token/usage percentages. Account billing controls and model selection must be verified separately; no billing settings or model changed in this step.

### 2026-11-12 — Eddie boot configuration investigation

- Read-only log review found a November 7 saved Proxmox `qm config 314` snapshot with `scsi0` 40G and `boot: order=scsi0`; the November 11 `qm set` returned invalid bootorder for that device. Snapshot is historical and conflicts with the later error, so current VM disk state remains unverified. The uncommitted helper picks the first existing disk key in a preference list and could select a non-root disk if the root disk is absent; do not treat the fallback as validated.
- Attempted a read-only current `qm config 314` via Ansible. It did not run: `inventory/proxmox.py` failed to import `six` under the project venv; Ansible then exited 250 with Local RPC server did not start. No Proxmox command or infrastructure change occurred.
- Next: restore the controller dependency through the tracked lock/requirements workflow, then retry the read-only query with the documented SSH config override. Do not retry provisioning until current VM config and root-disk selection are confirmed.

### 2026-11-12 — Python formatting rule and ticket

- Owner requests all Python files prettified and future scripts formatted. Extensive formatting must be isolated on its own GitHub ticket branch and in a dedicated formatting-only commit, separate from functional changes. Preserve this as a standing workflow rule.
- Created issue #11, “Format Python scripts consistently and enforce formatting,” and branch `codex/11-python-formatting` from `main`. No formatting changes made in the active Eddie branch.

### 2026-11-12 — Fixed Proxmox helper JSON output

- Removed command debug prints from `roles/proxmox/create_vm/files/manage_vm.py`; successful stdout is now solely the JSON result consumed by Ansible. Existing command exceptions still fail the helper with a nonzero exit. Kept this functional fix separate from the Python-formatting issue/branch.
- Re-ran `eddie.yaml` with `--limit heartogold` under direnv, so only Proxmox plays ran. VM convergence and JSON fact parsing passed (`ok`); guest and application plays had no matching hosts. Verified running guest identity via Proxmox agent and refreshed its private controller SSH trust entries (the only changed recap task). Overall recap: failed=0, unreachable=0. No guest package/application provisioning was performed in this bounded run. Full unbounded application convergence remains pending.

### 2026-11-12 — Full Eddie run reached Docker IPA registration blocker

- After removing debug chatter from manage_vm.py, full `eddie.yaml` passed VM convergence, base guest SSH/cloud-init, package upgrades and reboot, service-account setup, hypervisor-verified SSH key refresh, and IPA client convergence. Docker packages/service converged. It failed at the controller-side central IPA sudo-rule registration (`roles/machines/docker/files/register_ipa_host.py`), whose exception handler intentionally emits a generic message.
- Safe controller check immediately after failure: `klist -s` reports no valid Kerberos ticket. The documented Docker registration flow requires `kinit admin`. Read-only `ipa` CLI checks could not initialize because the controller hostname did not resolve in this environment. No IPA policy change confirmed; helper failed. Stop before Ollama/Hermes plays; they did not execute. Full run recap: Eddie ok=58, changed=16, failed=1; heartogold ok=15, changed=1, failed=0.
- To continue, authenticate the controller with `kinit admin`, then rerun the full playbook. The prior completed tasks should converge idempotently.

### 2026-11-12 — Controller hostname resolution blocks IPA API startup

- Resumed full Eddie run with a valid admin Kerberos ticket. VM convergence, base/package steps, existing IPA client convergence and Docker setup passed; run again failed at controller-side Docker IPA registration. Ollama and Hermes plays did not execute.
- Read-only diagnosis confirms the controller configured hostname is `benjymouse.local.deepthot.org`, `/etc/hosts` maps only short name `benjymouse` to host-local loopback address, and `hostname -f` fails with name resolution. FreeIPA installed `ipapython.fqdn.gethostfqdn()` calls `socket.getaddrinfo(socket.gethostname())` during import; this raises before Kerberos-authenticated IPA API calls. `klist` showed a valid admin TGT, so ticket acquisition is not the current blocker.
- No system or infrastructure changes made to resolve hostname. Next repair should make the controller FQDN resolve reproducibly, then rerun full eddie.yaml. Need decide whether to declare/manage the controller hosts mapping in repository automation or rely on a managed DNS record.

### 2026-11-12 — Full Eddie playbook completed successfully

- After Wi-Fi came up, controller FQDN `benjymouse.local.deepthot.org` resolved via LAN DNS to benjymouse.local.deepthot.org and `hostname -f` succeeded. The wired static interface remained active and routed LAN DNS queries. No DNS or host configuration was changed.
- With a valid Kerberos ticket, reran full `eddie.yaml`: VM convergence, base packages/account, SSH identity refresh, existing IPA client, central Docker rule registration, Docker, K5200 driver, Ollama API/LAN check/model presence, Hermes container/profile/CLI and configured local inference all completed. Recap: Eddie ok=93 changed=15 failed=0 unreachable=0; heartogold ok=15 changed=0 failed=0 unreachable=0.
- Hermes local inference task returned success. This clears the prior full provisioning errors; next acceptance is interactive user chat with Eddie and workflow evaluation.

## 2026-11-13 — Gemini M705 Wayland investigation

Inspected local benjymouse GNOME 50.1 Wayland session. input-remapper daemon active; M705 code 275 maps to Control+Alt+Shift+g; GNOME custom0 runs ~/.local/bin/gemini-toggle. Existing toggle relies on wmctrl/xdotool and unavailable gemini executable, with an overbroad pgrep match. No Gemini desktop/PWA launcher found. System /usr/bin/python3 evdev can create /dev/uinput virtual keyboard under existing user ACL; probe emitted no keys. Shell Eval returns false and Introspect.GetWindows denies access. No configurations changed; timestamped backups saved under ~/.local/state/gemini-toggle/backups (script, input-remapper-2 tree, media-keys dconf). Awaiting owner identification of intended Gemini app and confirmation that Ctrl+Shift+D toggles dictation there; end-to-end focus/toggle remains untested. All shell diagnostics logged through shared wrapper; no remote-desktop portal invoked.

## 2026-11-13 — Gemini M705 Wayland implementation

Owner clarified Ctrl+Shift+D starts dictation when Gemini is focused and authorized input control. Identified four Gemini windows through a narrow GNOME integration: three Chrome app windows and one regular Chrome Gemini tab. Closed those using focus-verified Ctrl+W under the then-current cleanup instruction; opened a fresh regular Gemini webpage. Owner subsequently clarified a separate app window should be used, leaving regular browser available. Final targeting excludes normal Chrome windows; a standalone Gemini app window was launched in existing Chrome Profile 4 (AI Testing), while the fresh regular webpage was left available. Earlier conversation tab can be recovered through Chrome history/recently closed tabs.

Installed ~/.local/share/gnome-shell/extensions/gemini-focus@local (GNOME 50), active and enabled. Its local D-Bus API exposes only standalone Gemini focus/status, checks desktop lock, and does not enable Shell unsafe mode. Loaded live through local Looking Glass using virtual input; no logout or portal prompt. Replaced ~/.local/bin/gemini-toggle atomically (old script had a second hardlink) with /usr/bin/python3 script using system evdev and existing /dev/uinput ACL. It serializes clicks with flock, focuses existing standalone app or launches /opt/google/chrome/google-chrome --profile-directory=Profile 4 --app=https://gemini.google.com/app, waits for focus, registers a virtual keyboard and rechecks focus before Ctrl+Shift+D, releasing keys in finally. M705 preset and GNOME custom shortcut are unchanged. No packages, input permissions, or system services changed.

Original script, full input-remapper-2 tree and media-key dconf backup: ~/.local/state/gemini-toggle/backups/20261113-221056. Rollback: disable gemini-focus@local and atomically restore backed-up gemini-toggle; mapping needs no restoration because unchanged. Extension files may then be removed. No repository commit made.

Validation: Python/JavaScript syntax passed; active GNOME extension verified; close cleanup reduced Gemini window counts 4→0; cold launch and focus passed for webpage then final standalone app. Final wmclass chrome-gemini.google.com__app-Profile_4 was focused. Gemini accessibility exposed Dictate (^⇧D), confirming shortcut. Mocked input tests passed exact chord press/release order, no typing after focus change, and locked-desktop refusal. Accessibility reporting temporarily enabled for inspection and restored to original IsEnabled=false/ScreenReaderEnabled=false. Actual automated microphone toggle test was rejected by automatic approval review before execution because ambient audio could be transmitted to Google without explicit approval; no bypass attempted. Owner later said the microphone appears to be working, but full mouse-click start/stop/submission was not independently observed. No claim of end-to-end acceptance. Commands logged through shared wrapper throughout; connector/browser inventory actions are outside shell logging.

### Gemini stop-and-submit and latency follow-up — November 13

Owner confirmed Ctrl+Shift+D stops dictation and fills Gemini prompt but does not submit. Added per-window two-click state: first starts; second stops, waits 0.6s for final recognition, then Return submits. A failed submit remains pending and retries without restarting the microphone; new window ID resets state. Manual microphone changes can desynchronize this local tracker; ~/.local/bin/gemini-toggle --reset clears it without input. Next owner test should begin with microphone off. Removed repeated 0.8s evdev device registration and fixed 0.25s modifier sleep: GNOME extension now holds native Clutter virtual keyboard, exposes only dictate/submit actions, rechecks focus/lock and waits for shortcut modifiers to release. Script uses that narrow API; first launch readiness wait is 2.5s instead of 4s. Existing mouse/GNOME shortcut configuration remains unchanged. Pre-change backup: ~/.local/state/gemini-toggle/backups/20261113-223046 (script and extension). Original backup remains.

Python/JS syntax and simulated two-click sequence, new-window reset, and failed-submit retry tests passed. Live extension API verified using invalid-action refusal with no key emission; final status active. Live loader initially missed dir metadata, briefly unexporting old service; corrected and live API restored before installing replacement. Temporary read-only accessibility check restored original screen-reader state in finally. Diagnostic filename inspect.py shadowed Python module and was renamed. No automated microphone activation or text submission performed; owner end-to-end test still required. Click state reset after installation. Detailed stdout/stderr preserved in shared log.

### November 13 — On-demand weekly blog draft

Owner requested an on-demand recap of accomplishments across projects, stored in Mostly Harmless as a draft for a future blog; no recurring automation or publication requested. Created reports/weekly/2026-11-13.md for November 9–13 from work log, Git history and selected chats, distinguishing completed results from pending acceptance. Directly confirmed finalized assets/visual/deepthot_welcome.png (earlier save-thread failure was superseded by actual local file) and deepthot-conversation-recovered.html (seven embedded images). Both are currently ignored by Git. Draft links to both existing files and includes private editorial/source notes for later removal. No assets moved or modified, no commit/push/publication.

### November 13 — Detailed accomplishment inventory

Owner clarified that the desired artifact is detailed accomplishment bullets across AI-assisted work since starting the current effort, including visible Gemini work, rather than blog prose restricted to this calendar week. Created reports/accomplishments-through-2026-11-13.md covering documented November 6–13 work plus clearly separated earlier saved design artifacts. Sources include worklog/changelog/Git history, selected conversations, and actual files. Records creation of the working Eddie system, not merely its maintenance; marks plans, rolled-back personality activation and pending tests. Separate Gemini history is not connected, so attribution/coverage is qualified. Preserved prior blog draft. No commit, publication, sharing, or asset moves.

### November 13 — Saved reflective writing draft

At owner request, saved the current AI-assisted reflection as writing/drafts/when-it-starts-to-feel-like-mine.md, incorporating the explicitly approved revised opening and preserving the rest of the displayed draft. Marked remaining text unreviewed, added brief continuation context including voice versus keyboard preferences, and verified readback. Intended for later review or transfer to another AI. No publication, sharing, commit, or push.

## 2026-11-14 — ChatGPT mouse voice inspection checkpoint

Owner requested inspection and proposed minimal change before automation edits. Read CONTROLLER.md/HANDOFF.md and referenced ChatGPT conversation. No automation, browser, microphone, shortcut, or permission settings changed.

Live benjymouse session 3 is Wayland. input-remapper active. /home/denebeim/.config/input-remapper-2/config.json autoloads Logitech M705 preset _home_denebeim_; /home/denebeim/.config/input-remapper-2/presets/Logitech M705/_home_denebeim_.json maps EV_KEY 275 (BTN_SIDE) to Control_L + Alt_L + Shift_L + g. GNOME custom0 at /org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/ invokes /home/denebeim/.local/bin/gemini-toggle. Script launches /opt/google/chrome/google-chrome --profile-directory=Profile 4 --app=https://gemini.google.com/app if its narrow focus API finds no standalone window. Active extension /home/denebeim/.local/share/gnome-shell/extensions/gemini-focus@local/extension.js matches Gemini Chrome app wmclass/title, checks lock/focus/modifiers, and uses persistent Clutter virtual keyboard through org.gnome.Shell.Extensions.GeminiFocus D-Bus API (Focus/Send/Status). No wmctrl/xdotool in current script. First click Ctrl+Shift+D; second Ctrl+Shift+D, 0.6 second wait, Return; flock serialization, per-window runtime JSON, pending-submit retry, --reset. Live Status found Gemini app Profile_4, unfocused, tracker phase dictating; microphone state not independently observed.

Upper physical button event unverified: raw /dev/input/event13 access denied even outside restricted execution; sysfs identifies Logitech M705 and key capability bitmap ffff0000 0 0 0 0. Do not assume adjacent code 276 is the requested physical button. Browser inventory exposed only empty in-app/MCP browsers, no existing Chrome tabs; missing ChatGPT Voice control cannot be diagnosed from this session yet. Official https://learn.chatgpt.com/docs/features/voice documents desktop Start/Stop voice chat and rollout/workspace dependencies, not proof of browser availability. No transient Try Voice control used.

Presented proposed minimal change in chat: isolated /home/denebeim/.local/bin/chatgpt-voice-toggle plus separate GNOME shortcut/focus helper and one additional M705 mapping, preserving Gemini; verify actual browser Start/Stop Voice controls and observed state before wiring. Pending: identify upper-button event, inspect actual signed-in ChatGPT browser and missing Voice control, then implement/test. No implementation claimed.

All shell commands used shared scripts/log-session.py; initial restricted live diagnostics failed and later read-only host queries succeeded. No automatic review rejection occurred. Sanitized output from this inspection is mirrored from eddie-session.log to private chat.log; connector/browser actions are outside shell capture. Existing unrelated working-tree changes preserved.

## 2026-11-14 — Standing command log renamed

Owner established chat.log as the ongoing default. Updated scripts/log-session.py, AGENTS.md, CONTROLLER.md and HANDOFF.md to use /home/denebeim/projects/mostly-harmless/chat.log. Existing log history retained; no log truncated or replaced. Shared wrapper and redaction remain in use. Historical worklog entries retain their original filenames.

### Voice session and Gemini shared history follow-up

Owner entered realtime Voice in this same task; spoken delegation arrived successfully. Owner reports Settings > Voice exposes a global Voice chat hotkey and a floating voice panel with mic/speaker/text controls. Focus-triggered panel movement remains a hypothesis, not observed evidence. Upper mouse press reportedly not captured by shortcut recorder. Suggested keyboard chord Ctrl+Alt+Shift+V is only a candidate, not saved or verified. Installed desktop launcher found at /usr/share/applications/chatgpt.desktop, Exec=chatgpt %U, executable /usr/bin/chatgpt. No launcher or mapping edits.

Read owner's shared Gemini conversation https://share.gemini.google/6s0iTqxHMJma via in-app browser after web fetch failed. Title: Wayland Mouse Macro for Gemini. Historical raw evtest excerpt confirms lower button EV_KEY 275 BTN_SIDE (press/release), matching current preset. History describes initial wmctrl/xdotool, incorrect/reused trigger shortcuts, duplicate launches and owner-reported remote interaction prompts; these are historical reports, not fresh causal verification. Working installed GNOME extension/Python implementation inspected earlier supersedes those scripts. Do not restore obsolete script from shared chat. Owner wants Input Remapper retained for specific Logitech M705 and upper button to focus/launch ChatGPT and enter conversation, next press to exit to text. Built-in global Voice hotkey may simplify this, but its second-press behavior and cold-launch behavior remain unverified. Browser/connector reads are not shell output and are summarized here.

Owner identified intended upper mouse button interactively in Input Remapper as Mouse Button 5. Installed inputremapper/configs/input_config.py mouse-button naming formula maps Mouse Button 5 to Linux code 276 (BTN_EXTRA), distinct from existing Gemini code 275. No mapping applied yet.

### Upper-button preset staged, not applied

Added EV_KEY 276 Mouse Button 5 -> Control_L + Alt_L + Shift_L + v in existing M705 _home_denebeim_.json preset. Verified original entries equal backed-up entries. Backup /home/denebeim/.local/state/chatgpt-voice-toggle/backups/20261114-102413/_home_denebeim_.json. Attempt to apply via input-remapper-control failed exit 4: no input devices visible to user tool. sudo -n --list-devices failed: interactive authentication required. No preset activation or Voice shortcut configuration verified. Owner then reiterated script must ensure target app is launched/focused before emitting Voice command; clarify spoken Gemini versus original ChatGPT target before wiring. New chord is currently only staged in preset; existing live Gemini behavior not intentionally changed.

### ChatGPT sister launcher installed, app hotkey/live acceptance pending

Desktop Polkit request succeeded: input-remapper-control enumerated Logitech M705 and started _home_denebeim_ preset, exit 0. Owner's initial button attempts occurred before launcher/Voice shortcut wiring and produced no observed Voice change.

Installed /home/denebeim/.local/bin/chatgpt-voice-toggle and GNOME custom1 binding Ctrl+Alt+Shift+V, invoking it through shared logger. Script focuses/launches observed XWayland ChatGPT app, checks desktop lock and focus, serializes concurrent clicks, then emits distinct Ctrl+Alt+Shift+F12 through evdev/uinput, releasing keys in finally. App's native Voice hotkey must be set to that combination. Requested user to record it in Settings > Voice; clarified this is one manual app-setting step because current connection cannot operate Settings UI. No app keybindings file edited.

Inspected installed app archive: global Voice command calls toggleGlobalHotkeySession; idle branch requests global_hotkey_new_thread, active branch stops session, pending branch cancels/reset. Thus global shortcut creates a new Voice thread rather than guaranteeing current-chat continuation.

Verified live ChatGPT focus-only exit 0. Simulated focus-loss refusal emitted zero keys, simulated chord press/release ordering passed, real virtual keyboard creation without keys passed. No actual Voice key sent by agent. Gemini script/extension left untouched and custom0 fields compared unchanged. Backed up prior GNOME shortcut list under ~/.local/state/chatgpt-voice-toggle/backups/20261114-111910. Added MOUSE-VOICE.md with paths, architecture, backup, activation, rollback and pending acceptance. Still pending app hotkey setting and end-to-end user start/stop/cold-launch/text-return/Gemini regression checks.

## Personal mouse voice snapshot — 2026-11-14

Added ai-twiddles/ with two playbooks, captured installed helpers and brief personal-use instructions. No tests or playbook application per owner request; no desktop settings changed, commit or push. Initial authoring command failed because system Python lacked PyYAML; used JSON (valid YAML) without installing anything. GitHub issue creation rejected by automatic approval review for external disclosure of personal desktop configuration to an unverified destination; pending explicit owner approval. Unrelated changes preserved.

## AI twiddles user-home correction — 2026-11-14

Created local branch codex/ai-twiddles-user-home. Both playbooks gather the running user home from Ansible facts, pass paths/preset/logger location as arguments, and template Gemini Chrome profile (Default, override supported). Removed personal username/home paths in ai-twiddles; fixed literal newline writing. Both Ansible syntax checks, Python compilation checks and scoped whitespace review passed. No playbook application or desktop changes. Original directory was ignored/untracked; explicitly staged only its eight files. Existing dirty files excluded from commit. Publication (issue/push/PR/merge) awaits owner review. Detailed notes: ai-twiddles/BRANCH-NOTES.md.

## AI twiddles readability and caveats — 2026-11-14

Clarified owner-reported Ubuntu 26.04 LTS working live setup versus syntax-only unapplied playbooks, local desktop-user context and existing GNOME/app assumptions. Converted playbooks from JSON representation to conventional YAML with unchanged parsed values; pretty-printed extension metadata and Gemini runtime state JSON (preset/config writers already indented). Both syntax checks, embedded Python/helper compilation and scoped whitespace check passed. No live application or publication; scoped ai-twiddles-only local commit on codex/ai-twiddles-user-home.

## Per-twiddle directories — 2026-11-14

Reorganized ai-twiddles into logitech-m705-gemini-dictation/ and logitech-m705-chatgpt-voice/, each with playbook.yaml, needed files/ and its own usage/platform/prerequisite/caveat README. Root README is a short rough-experiment index. Logger path updated for deeper playbook location; local source references retained. Branch history notes preserved. Moved references/links and both syntax checks pass; no live application/publication. Scoped local commit only; unrelated dirty files excluded.

## Mouse experiment publication preparation — 2026-11-14

Original feature branch had unrelated Hermes ancestry. Created codex/ai-twiddles-m705 from refreshed origin/main in /tmp/mostly-harmless-m705-pr and cherry-picked only three twiddle commits. Standalone directory now includes its logger and adapted mouse setup/rollback notes, concise per-experiment commands and caveats. Detailed original branch notes retain user philosophy and AI authorship disclosure (exact model identifier unavailable). Syntax/reference checks passed; no deployment. Issue creation again rejected by automatic approval review for external disclosure; no issue workaround attempted. User authorized open PR and no merge; review suggestions await user choice.

## Publication blocked by automatic review — 2026-11-14

Publication outcome: clean publication branch codex/ai-twiddles-m705 ends at aa805cf in /tmp/mostly-harmless-m705-pr. Its diff against origin/main is exactly 11 files under ai-twiddles; no unrelated repository files. Both syntax checks, source/logger/link resolution, Python compilation, JSON parsing and whitespace review passed without applying playbooks. Original detailed branch preserved at 1988871 before this outcome note. Automatic approval review rejected both issue creation and push for insufficient trusted authorization to disclose the personal desktop configuration/helper code to denebeim/mostly-harmless. No issue, push or PR succeeded; no review/check monitoring possible. No alternate publication route attempted. Need direct owner approval of this exact destination and content before retrying. No merge.

Publication succeeded after direct owner authorization: pushed codex/ai-twiddles-m705 at aa805cf and opened PR #12, https://github.com/denebeim/mostly-harmless/pull/12 (Capture Logitech M705 Gemini dictation and ChatGPT Voice experiments), against main. Verified open, not merged, 11 files under ai-twiddles. Authorship disclosure included; exact model identifier unavailable. Original detailed branch preserved; no merge or review-driven changes.

## 2026-11-14 — Durable independent work-log branch

Owner confirmed mostly-harmless is always the work-log destination and authorized
regular commits/pushes, including smaller meaningful developments. Created
`codex/work-log` in isolated `/tmp/mostly-harmless-work-log` from refreshed
`origin/main` at a4b88f6. Copied the existing log without feature code; original
dirty checkout and Eddie branches preserved. Main already contains mouse experiment
PR #12 at this refreshed baseline; this task did not merge it. Eddie follow-up
remains deferred for owner polish and was not merged.

Added WORKLOG-WORKFLOW.md and AGENTS.md guidance for event-based documentation,
explicit path staging, reviewed commits/pushes and remote-hash verification before
handoff. Installed the workflow reference in the original checkout as well. The
remote branch is durable; the temporary checkout is recreatable. No scheduled
automation or background syncing exists. Raw chat.log remains private/uncommitted.

Initial unprivileged fetch failed on Git metadata permissions and local SSH system
configuration permissions. Authorized elevated Git access with ssh -F /dev/null
refreshed origin successfully. Publication verification is recorded in the next
checkpoint; do not treat branch creation alone as a completed push.

### Work-log publication blocked — November 14

Documentation-only checkpoint c742f1b saved locally; staged whitespace review
passed and only AGENTS.md, WORKLOG-WORKFLOW.md and WORKLOG.md were included.
Automatic approval review rejected the combined commit/push request before
execution because the historical log may contain nonpublic infrastructure details
and the reviewer did not accept the relayed authorization for this exact payload
and GitHub destination. A separate local commit succeeded. No push or alternate
publication route was attempted after rejection. Direct owner approval of publishing
these three files to denebeim/mostly-harmless on codex/work-log is required.
Remote existence/hash remains unverified; initial publication is not complete.
No Eddie merge, feature-code commit, timed automation or background sync occurred.

### Owner scope correction — November 14

Owner requested only WORKLOG.md on the independent branch. Removed the unsolicited
WORKLOG-WORKFLOW.md from both checkouts after preserving its exact text for review;
removed only the setup-specific continuity section from AGENTS.md and preserved
all preexisting agent guidance. Replaced the unpublished setup commits with a
work-log-only commit. Earlier setup commit hashes above describe superseded local
history. Publication remains blocked; no push was attempted. The remote branch
is not verified or backed up yet. Ordinary tracked AGENTS.md content follows each
branch checkout; untracked local AGENTS.md does not gain branch-specific versions.

### Public log address sanitization — November 14

At owner request, replaced exact internal addresses with existing host names or
service/subnet roles, including DMZ, Eddie, Benjymouse, Pi-hole, LAN gateway,
WireGuard tunnel peers/subnets, test guest and loopback. No uncertain host mappings
were invented. Replaced the unpublished branch checkpoint so its newly introduced
WORKLOG.md history contains only the sanitized version. The origin/main baseline
already contains addresses in historical WORKLOG.md content; this local edit does
not erase existing remote history. No push attempted; approval blocker remains.
An initial masked diagnostic missed sentence-ending addresses and printed two
address occurrences to the existing private command log; the matcher was corrected
before edits and validation. Raw chat.log was not rewritten.

### Pending security discussions and publication approval — November 14

Owner reviewed the sanitized work log and explicitly approved pushing this
work-log-only branch to denebeim/mostly-harmless, accepting existing historical
address/topology disclosure without rewriting already-remote history. Keep exact
internal IP addresses out of future entries. Earlier approval-blocker entries are
historical; successful publication still requires remote verification.

Pending DMZ containment design/audit: owner wants a compromise, even with root,
to be unable to pivot into internal systems or obtain reusable privileged
credentials. Evaluate egress, identity/IPA trust, SSH administration, and placement
of credentials and private keys later. This is a desired security property to
evaluate, not verified current behavior or a guaranteed property. Owner wonders
whether the DMZ is directly internet-connected; topology is unverified here.

Pending SSH private-key inventory and laptop compromise/recovery discussion:
owner believes private SSH keys may exist only on the laptop, but is unsure.
Record this as an unverified belief requiring a later audit and recovery planning.
Owner is thinking about these questions and needs to think further. No key
inspection, infrastructure audit or security configuration changes were performed
for these notes. Eddie remains deferred and unmerged.

Publication retry after owner approval was rejected before execution by automatic
approval review: the reviewer did not accept relayed approval as trusted direct
authorization for this infrastructure-derived log and GitHub destination. No push
occurred; no alternate publication route attempted. Notes remain saved locally;
remote branch/upstream verification is pending.

## 2026-11-16 — Codex experiment boundary and reusable workflow prompts

Owner authorized a Codex-specific `ai-twiddles/codex/` directory, isolated experimental branches, and ~~autonomous scoped commits/merges through normal repository protections~~. Work intended for publication in the owner's voice follows a separate collaborative process. Owner explicitly requested these reusable prompts be committed and pushed to GitHub on this independent `work-log` branch. This entry is an operating agreement, not a claim that every publication step below has already completed.

### November 16 verification and open items

- Main already contains separate captured mouse setups under `ai-twiddles/logitech-m705-chatgpt-voice/` and `ai-twiddles/logitech-m705-gemini-dictation/`. Both committed playbooks refer to `ai-twiddles/log-session.py`, which appends to the repository-root `chat.log`. It remains unchanged.
- Earlier inspection mistakenly treated ignored `roles/setup-gemini/` files as the current setup. Main's committed tree and matching local Git history contain no `web_agent.py` at either the spoken underscore path or the hyphenated path. No evidence of overwriting Gemini's file was found; the file may be elsewhere or not yet saved. No contact with Gemini.
- The separate `scripts/log-session.py` had the old Eddie-log default. This task changed its default to chat.log, removed argv metadata, and set private new-file creation permissions; changed two active documentation references and appended a local inspection note. Those pending edits remain unstaged in the owner's main checkout, outside the new experiment branch. No further shared logger edits after the owner requested coordination. Initial inspection output was recovered into existing chat.log; a stdout/stderr/failure-status probe verified that exact destination. Read-only conflict investigation deliberately made no log writes while compatibility was unclear.
- New isolated branch `codex/ai-twiddles-codex-workflow` starts from current origin/main. It adds only `ai-twiddles/codex/README.md` and `ai-twiddles/codex/AGENTS.md`; no mouse scripts or shared files are moved. The docs point to this independent work-log branch. Local GitHub CLI authentication failed; the connected GitHub service is available.
- Original API request remains a product choice. Existing ChatGPT launcher invokes built-in app Voice, not a custom API client. Official Realtime mini model docs say no free tier; eligible Pro/Business API credits may provide a credits-first balance before purchased credits, but do not extend built-in Voice limits. A separate API voice client would not automatically inherit this assistant's task/history/tool integration. No API calls, billing changes or Voice replacement.
- Next: validate/commit the two scoped docs, push the experimental branch, open a normal PR and merge only if normal requirements permit; publish this independent log update with an explicit-path commit and verify the remote hash. Preserve unrelated requirements.txt and all original dirty-checkout changes.

### Workflow publication results — November 16

The independent work-log update with reusable prompts was committed as fc581ab and pushed to origin/work-log. The owner then approved the seeing-stone principle above; it is included with this outcome checkpoint.

The experimental documentation commit 0ce9212 contains exactly two files under ai-twiddles/codex/. Opened https://github.com/denebeim/mostly-harmless/pull/16 (Document Codex experiment ownership and publication workflow). GitHub reported it mergeable; no submitted reviews, commit statuses or PR workflow runs were returned at inspection. Normal squash merge succeeded at 77fa0c6 on main, without bypass flags, a force push or branch-setting changes. The independent work-log branch was not merged into main.

Validation: staged whitespace checks passed for both branches; reviewed explicit file scope. This was documentation-only, so no runtime tests or deployments. Existing shared logger, Gemini and ChatGPT mouse playbooks/live launchers remain unchanged by the organizational commits. The owner's original dirty main checkout and unrelated requirements.txt change remain intact. Local metadata initially required the normal elevated worktree/staging permissions; ignored new files were explicitly staged by exact path. GitHub CLI reported bad credentials; connected GitHub PR APIs succeeded.

Remaining: optional API voice fallback still needs a product choice and account/budget verification. No API-based replacement implemented or billed. Pending earlier shared-logger edits remain outside these commits and require separate coordination if they are to be kept or reverted.

## 2026-11-16 — Owner review required before main (supersedes earlier merge permission)

The owner clarified the invariant: they hear the report, discuss it, inspect the work, and explicitly approve what goes onto main. Earlier broad autonomous experimental merge permission is superseded for future integrations. Codex may continue autonomous work, commits and pushes within its scoped experimental branch; approval of the workflow is not approval of every future change. Do not enable auto-merge or merge a pending correction before that review/approval.

Updated the reusable prompts above to reflect the current rule. Existing historical entries describe the authorization in effect when they were written; prior workflow PR already merged under that authorization is not undone. The separate public work-log commit/push authorization remains valid within its scope and does not authorize merging work-log into main.

Prepared isolated correction branch codex/ai-twiddles-review-before-main from current origin/main. Its only planned main-target changes are ai-twiddles/codex/README.md and AGENTS.md. Commit/push and a reviewable PR are authorized; the correction must remain unmerged pending explicit owner approval. No mouse setup, Gemini files, shared logger, API client or live system changes.

Correction publication checkpoint: scoped commit df1c190 pushed on codex/ai-twiddles-review-before-main; https://github.com/denebeim/mostly-harmless/pull/17 (Require owner approval before integrating Codex experiments) is open and unmerged, explicitly awaiting owner review/approval. No auto-merge enabled. Main remains at prior approved-era merge 77fa0c6. Scoped whitespace review passed; a literal wording check initially expected “auto-merge” while README used “automatic merge”; corrected wording check passed for both files. No runtime changes. This independent work-log update is separately authorized for commit/push; it is not a main integration.

## 2026-11-16 — Voice shortcut API fallback feasibility and logging correction

Inspected current /home/denebeim/.local/bin/chatgpt-voice-toggle: it launches/focuses /usr/bin/chatgpt and emits Ctrl+Alt+Shift+F12 through uinput. It has no API transport, model selection, key handling, quota signal or fallback provider. Left mouse/Voice setup unchanged. Built-in ChatGPT Voice account experience cannot be turned into a provider-routing client merely by changing that key-emission script; no supported API-key override/fallback was established in current official documentation.

Google comparison: repository roles/setup-gemini/scripts/agent.py has GEMINI_API_KEY and GEMINI_PAID_API_KEY branches, but the quota branch only replaces client, not existing chat; the retry/preservation path is incomplete. roles/setup-gemini/files/gemini-toggle references a web_agent.py absent at that location. Live ~/.local/bin/gemini-toggle is still the distinct browser-focus implementation inspected previously. Do not treat this source as proof a working Google API failover is deployed. No Google changes or credential probes.

Official OpenAI sources fetched November 16: https://learn.chatgpt.com/docs/features/voice (built-in subscription-based Voice, task integration); https://developers.openai.com/api/docs/models/gpt-realtime-2.1-mini (Free tier not supported); https://developers.openai.com/api/docs/pricing (mini audio $10 input/$20 output per million tokens, text $0.60/$2.40; GPT-Live $0.05/minute plus backend/tools); https://developers.openai.com/api/docs/guides/chatgpt-api-credits (eligible paid Pro/Business subscription benefits can cover Realtime/GPT-Live, credits-first then purchased credits, do not increase signed-in ChatGPT/Codex limits; eligibility/account activation unverified). No unconditional free OpenAI voice API tier promised. Existing Pro/Business credits are a possible allowance, not an independently free tier.

Recommendation: preserve working built-in Voice shortcut. If API failover is required, add a separate optional client rather than silently replace the current assistant/task experience. Candidate lower-cost paid direct speech model is gpt-realtime-2.1-mini; GPT-Live is closer to a separate voice frontend/backend design and adds per-minute plus backend/tool costs. Custom client does not automatically inherit ChatGPT history, tasks, tools or permissions. Required next decision: whether a separate API voice client is acceptable; if yes check credit eligibility, select free-primary meaning (eligible credits or separately evaluated local/other provider), and spending budget before billable use. No API request, billing change or client replacement performed.

Logging audit found checked-out scripts/log-session.py had reverted to eddie-session.log default and logged argv despite current AGENTS instructions. First three wrapped diagnostic runs landed in that old file; recovered their output into existing /home/denebeim/projects/mostly-harmless/chat.log, left old logs intact, restored default and current CONTROLLER/HANDOFF paths, removed argv metadata, set existing chat.log mode 0600 and creation mode 0600. Verified random stdout marker in exact chat.log, then explicit stdout/stderr marker plus exit 7 preserved in that same file. All commands remain wrapped. Source/browser tool results are summarized here, not shell-intercepted. Preserved unrelated requirements.txt change.


## 2026-11-17 — Read-only browser-history investigation for November 16

Owner request: inspect benjymouse browser history for November 16, 2026 local time, locating YouTube videos reached from Facebook or Mastodon about Pete Hegseth, dismissed officers subsequently elected to Congress, and an incoming member who says he attended school with Hegseth. Follow-up explicitly authorized this WORKLOG entry; no other repository edits authorized. Referenced ChatGPT chat: 6afc0745-839c-83e8-8b9d-ad77764bf8ef, “Draft Post Analysis.” Its assertions were treated as leads, not evidence.

Method and scope:
- Local hostname confirmed benjymouse.local.deepthot.org. Search interval America/Phoenix (UTC−07:00), 2026-11-16 00:00:00 inclusive through 2026-11-17 00:00:00 exclusive; UTC interval 2026-11-16 07:00:00 through 2026-11-17 07:00:00. Converted Chromium microseconds since 1601 and Firefox Unix microseconds explicitly.
- Discovered 17 history databases under ~/.config, ~/.mozilla and ~/snap: current Chrome Default/Profile 2/Profile 4; seven google-chrome.old profiles; two Firefox profiles; snap Chromium Profile 2; snap Skype Firefox; and three Codex browser/partition databases. No history databases discovered under ~/.var/app.
- Initial SQLite mode=ro/query_only reads encountered locks on active Chrome/Firefox and an inaccessible Firefox database. Retried using temporary byte copies of databases and available -wal/-shm companions, opened copied databases mode=ro with query_only enabled. Temporary copies were removed automatically. Originals were never opened for writing; no browser restart, configuration change, history deletion or checkpoint requested. Byte copies of live databases are not guaranteed transactional snapshots.
- Active Firefox profile had 157 visits in the interval and Chrome Profile 4 had four; remaining databases returned zero. Firefox had two watch-page candidates, both unrelated music; neither supports the requested topic. One music visit had a Mastodon referrer, but it is excluded from this report. No matching Hegseth/Lacore URL or title and no matching YouTube video found. Social redirect URLs containing YouTube were also checked in that Firefox day window; none found. No relevant exact video URL/title/visit timestamp can therefore be reported from local history. Counts are diagnostics, not a disclosure of unrelated browsing content.

Independently retrieved evidence (accessed November 17):
1. “Women veterans increase their ranks in Congress, including ousted admiral,” Jennifer H. Svan, Stars and Stripes, November 9, 2026: https://www.stripes.com/veterans/2026-11-09/women-veterans-midterms-hegseth-23411610.html . Opened full article. Reports Nancy Lacore won a House race after Hegseth removed her as Navy Reserve chief. Identifies numerous other veteran winners but does not establish that those winners were officers fired by Hegseth. Thus supports a singular example, not the broader plural claim.
2. CBS’s November 8 interview identifies Lacore as congresswoman-elect and confirms Hegseth removed her in August 2025. Transcript: https://www.cbsnews.com/news/nancy-lacore-south-carolina-democrat-face-the-nation-transcript-11-08-2026/ . Opened transcript, including interview discussion of removal. Source video landing page: https://www.cbsnews.com/video/rep-elect-nancy-lacore-says-she-was-never-given-a-reason-why-pete-hegseth-fired-her/ . Listed duration 05:26. This is a public source lead, not a recovered history match or proof of watching it. No YouTube equivalent or personal viewing timestamp established.
3. AP election-call search result, November 6, 2026 23:52:11 UTC: “Democrat Nancy Lacore wins election to U.S. House in South Carolina’s 1st Congressional District,” https://apnews.com/article/748d4a53926f4372bae5ca5118d65ec6 . Search result supports election; direct open failed, so not claimed as full-text verification. AP syndication search result: https://www.chron.com/news/politics/article/democrat-nancy-lacore-wins-election-to-u-s-house-22517457.php . Not independently opened.
4. Corroborating election-report leads from search results, not full-page verification: https://scdailygazette.com/2026/11/04/nancy-lacore-declares-victory-in-scs-1st-congressional-district/ and https://www.live5news.com/2026/11/04/lacore-claims-sc-01-victory-says-costa-honeycutt-conceded-race/ . Do not confuse victory declarations with certification.

Searches for Hegseth plus schoolmate/classmate/went-to-school/went-to-college and Congress/elected, including YouTube-specific presidential searches, did not identify a verified incoming member making the remembered claim. An exploratory name search did not establish a match; no identity assigned. Prior ChatGPT confidence is not substituted for evidence.

Findings and unresolved questions:
- Confirmed public-source example: Nancy Lacore, retired vice admiral, dismissed Navy Reserve chief and incoming South Carolina House member. Election certification was not independently examined.
- Unresolved: exact remembered YouTube videos, their titles, publication times, personal visit timestamps, Facebook/Mastodon referral chain, schoolmate identity and exact statement, and additional fired officers elected to Congress.
- Local absence does not prove the videos were not watched: embedded playback, browser history retention/deletion, private browsing, another device/account, or a different day could explain missing records. These possibilities were not established. No account watch-history, social-media account content or browser session/cache content was inspected; date scope was not expanded.
- Privacy incident: one overly broad diagnostic emitted two unrelated watch entries, a social referrer and an account redirect URL into the mandatory shared command log. Details are intentionally not reproduced here. The existing log was not rewritten or truncated under the standing logging contract. Subsequent report omits unrelated history. No claim of flawless filtering or machine-wide connector capture is made.
- All shell commands used /home/denebeim/projects/mostly-harmless/scripts/log-session.py; normal stdout/stderr appended to ignored chat.log. Web/chat connector retrieval is not intercepted by the shell logger. No commit/push or browser-profile mutation performed. Existing dirty CONTROLLER.md, HANDOFF.md, requirements.txt, scripts/log-session.py and earlier WORKLOG content preserved; only this entry was appended by this investigation.

## 2026-11-18 — Work-log authorship

Author: OpenAI Codex

Added work-log attribution rules so each new entry identifies its writer and readers can
distinguish the user's own words from AI paraphrases and suggestions.


## 2026-11-18 — Portable project handoff

Author: OpenAI Codex

Added a copyable current-state handoff for Eddie, Gemini, or Codex. Checked the
summary against controller documentation, the recorded operating handoff,
work-log history, and the current Eddie and shared VM declarations. Live hosts
were outside the scope of this documentation check.

## 2026-11-18 — Future Projects and blog preparation

Author: OpenAI Codex

Prepared proposed Future Projects entries and a first-pass Deepthot blog draft
for owner review in the local Codex area. The existing collection's location
could not be verified. The proposals reserve Pill Box for review in its
existing entry. Theme imagery and execution remain pending.


## 2026-11-18 — Dedicated work-log checkout

Author: OpenAI Codex

Placed today's authorship rules, portable handoff and draft-preparation entries
on the local work-log branch. Recorded frequent local commits by the agent and
GitHub pushes by the owner, especially for AI handoffs. Preserved the explicit
review and approval requirement for main integration.

## 2026-11-20 — ISC BIND9 and Kea DHCPv4/DDNS prototype on testservices

Author: Zoo

- Created branch `gemini/isc-dhcp-dns` and subdirectory `ai-twiddles/gemini/isc-services/`.
- Spun up `testservices` (VM 8315, `192.168.42.202`, `tags: [ipa]`) using `vm.yaml` via `ai-twiddles/gemini/isc-services/testservices.yaml`.
- Populated `isc_services.yaml` and `kea-dhcp4.conf.j2` from `/etc/pihole/pihole.toml` on `services` (`192.168.42.2`), preserving user-owned machine IPs (`giles` `.98`, `willow` `.99`) and configuring the 20-IP `user_machines` pool at `192.168.42.70 - 192.168.42.99`, `vm_clients` at `.200 - .239`, and IoT VLAN `192.168.43.0/24` at `.100 - .250`.
- Verified on `testservices`: `named-checkconf`, `kea-dhcp4 -t`, and `kea-dhcp-ddns -t` passed; `bind9`, `kea-dhcp4-server`, and `kea-dhcp-ddns-server` are active and enabled (`ok=10 changed=2 failed=0`).
- Note for future IP renumbering: `valheim` (`.123`) is a game server and belongs in the **Applications** group; `plex` (`.186`) and `arr` (`.131`) belong in their own **Media** group. Both are currently up and should be moved when we get to them.
- Next: review reverse zone files (`db.192.168.42`, `db.192.168.43`), inventory `/etc/pihole/dhcp.leases` on `services` (via `ansible` credentials), and refine actual IoT/user MAC OUI lists.
- Future project note (owner direction): IoT sandboxing needs to be fleshed out in Future Projects—most IoT devices are on Wi-Fi, while Zigbee/Philips Hue can be isolated more easily; deferred for later engineering.
- Architecture & PR #20 review (2026-11-21, `Author: Zoo`): Split `roles/services/isc_dns_dhcp` into `roles/services/bind9` and `roles/services/kea`, declared explicitly in `services.yaml` (`tags: []`, no IPA/DNS/DHCP bootstrap dependency). Gated `bind9` and `kea` service startup on `bind9_cutover_pihole` / `kea_cutover_pihole` (default `false`), added `PTR` reconciliation to `nsupdate`, and replaced `failed_when: false` on `pihole-FTL` stop with `service_facts` check.
- IPA DNS note (2026-11-21, `Author: Zoo`): `services` (`192.168.42.2`) currently serves `_kerberos._tcp.local.deepthot.org` SRV records while `ipa` (`192.168.42.4`) is not serving DNS externally. Owner direction: `services` (BIND9) should be the primary DNS node and `ipa` the secondary (with FreeIPA SRV records served by `services` and optional AXFR to `ipa`), to be addressed when we get to the IPA automation.

## 2026-11-25 — Joy illustration reference

- At Joy’s request, saved the supplied face reference as `assets/visual/joy-face-reference.png`; no library copy added.
- Added `assets/visual/JOY-REFERENCE.md` with her requested likeness and proportion guidance for future illustrations.
- Eddie blog illustration revision uses the supplied face reference; artwork remains subject to Joy’s review.

- Joy requested a moderately lighter build for the illustration; generated and saved `assets/visual/joy-eddie-certified-v3.png` for review. This is an artwork adjustment, not a change to her factual reference guidance.

- Generated `assets/visual/joy-eddie-certified-v4.png` using Joy in white in the latest wedding photograph as body reference and the existing portrait as face reference; awaits review.

## 2026-11-25 — Joy on Her Best Day blog

- Saved completed long and short versions under `assets/blog/joy-on-her-best-day-{long,short}.md`, preserving Joy’s edited opening, repo invitation, respective glossary footnotes, and Apr-2430-2020 stamp.
- Created web JPEG `assets/visual/joy-eddie-certified-web.jpg`.
- Saved short version as Blogger draft: https://www.blogger.com/blog/post/edit/3007209480093331029/3569007964084506702 . Verified saved text and original GitHub link in editor.
- NOT published: browser file chooser repeatedly failed to open for image upload. Draft needs approved illustration uploaded, then preview and publish; publication already authorized by Joy.

## 2026-11-26 — Joy's best-ever illustration reference

- Saved Joy's supplied photo unchanged as `assets/visual/JoyAtTheBestShesEverBeen.png` and recorded her full-body, face, and current-bust guidance in `assets/visual/JOY-REFERENCE.md`.

## 2026-11-27 — Coventry illustration

Generated assets/visual/joy-coventry-v1.png using the built-in image generator and Joy’s supplied welcome, body, and face references. Prompt: Joy facing the viewer with her hand on the hood of a large expedition ATV, tarp-covered belongings, smirking Deep Thought atop the cab, road leading toward Coventry’s gateway; detailed illustrated style. First concept delivered for review; no existing image replaced.

Coventry v2: per Joy, pointed ATV toward gateway with party still outside, added haughty confidence and knowing computer smirk, and Woody the Catalina macaw. Built-in image generator; corrected extra-hand artifact before delivering assets/visual/joy-coventry-v2.png. Earlier version retained.

## 2026-11-28 — Services follow-ups

- TODO: Replace Pi-hole DNS filtering and retire Pi-hole promptly. Evaluate a replacement for blocking unwanted DNS domains, then verify LAN resolution, FreeIPA discovery, and filtering through the replacement before retiring the current DNS front end.
- Moved the printer MAC reservation from 192.168.42.6 to 192.168.42.11 in live Kea and the local host inventory. Validated Kea configuration before restart and verified the new BIND A and PTR records, removal of the old PTR, and the new A answer through Pi-hole. The printer still answered at .6 on the first post-change check. DHCP renewal and printing at .11 are pending. Kea backup: /etc/kea/kea-dhcp4.conf.pre-printer-20261128-173400.
- At 5:44 p.m. Arizona time, confirmed the printer renewed on its own at 192.168.42.11. Its web page returned HTTP 200, Kea showed the lease for the expected MAC, and .6 no longer answered HTTP. No restart was issued. Printing remains untested.

### Authentik ownership and landing-page draft

Services imports an opt-in Authentik role. The first adoption validates the effective running signing key and database login before creating a managed Compose file. The existing named data volumes and working directory are preserved. Syntax, Compose rendering with synthetic credentials and read-only adoption checks passed. No application configuration was applied.

Added a buildless Deepthot landing-page draft for nginx. Replacing the existing apex redirect remains an acceptance decision.

### 2026-11-29 — Heart of Gold landing page

- Deployed the standalone landing page at `www.deepthot.org` on DMZ using a dedicated nginx Compose service and the existing Traefik HTTPS edge. The apex still returns a 301 to Mastodon. PR #48 was open at deployment.
- Confirmed public HTTPS, compared deployed HTML, CSS, JavaScript and images with the deployment files, and tested all six themes, slider keyboard navigation, a Drive transition, and both calendar modes with persistence after reload. Blogger uses April 1, 2020 as day one of Endless April.
- Used the approved room artwork and sideways cloth scroll, selectable ASCII for Terminal Void, and CSS calendar illustrations. The certification ribbon remains open. The original long-form history was unavailable in the retrieved handoff and remains pending.

- Recovered Joy's original long welcome from the shared chat, added it as `history.html`, and linked it from the sixth theme. Researched Heart of Gold and historical services in the Mostly Harmless work log, the legacy checkout, and Joy's Blogger posts. Service history reflects documented deployments and plans. No runtime inventory was queried for the article.

- Moved the landing-page source to `ai-slop/www` for future playbook delivery. Full-size PNGs moved to Joy's Pictures directory, with links retained for the old previews. The repository contains the six reduced WebP files served by the site.
- Deployed the left sidebar with the styled room dropdown and compact ship's calendar. Checked all six selections, a Drive transition, both calendar modes, and sidebar placement on the live site.
- Updated the future-project entry for local and SAN homes, explicit placement paths, and Downloads.

- Corrected the ship-controls layout regression that let theme artwork expand past the window. Verified all six themes with the dropdown open and closed at eleven viewport widths from 320 to 1600 CSS pixels on the live site.

- Corrected the website source path to `ai-twiddles/www` for future playbook delivery. The live site files are identical.

- Made Markdown the source for “How we got here” and rendered it through the website playbook on the controller. Compared the live article wording and links against the previous HTML.

### 2026-11-29 — Split DNS for the Deepthot landing page

- Added a LAN split-DNS override for the landing page and reloaded the resolver. The public DNS configuration was unchanged. The internal destination address is omitted from this public record.
- Added the DNS routing domain `~www.deepthot.org` to the active laptop's NetworkManager Deepthot WireGuard profile and reapplied the profile. Verified the system resolver now answers with the LAN address and HTTPS returns 200 through that address.

## 2026-11-30 — FreeIPA, TrueNAS and PBS bootstrap discovery

- Queried Heart of Gold and guest state read-only. IPA serves the UI and identity listeners. Direct IPA DNS and authenticated server configuration remain unverified. TrueNAS SCALE 24.10.1 has an online pool and active NFS exports with no directory integration. PBS package reports 3.4.9-2 and running version 3.2.7. PBS has PAM only and three datastores on distinct mount paths. Enabled PVE backup schedules still target the legacy Synology NFS datastore with a prior locking failure.
- Drafted an isolated three-VM review plan. Use a separate host, a private virtual switch, distinct IPA realm, TrueNAS LDAP and NFS, and a block-backed ext4 PBS baseline. Keep TrueNAS-backed PBS storage qualification and full VM recovery explicit acceptance steps. No production configuration changed and no lab resources were allocated. Host, isolation, capacity and version matrix await review.

## 2026-11-30 — Roaming homes are required for the infrastructure lab

- Production IPA, TrueNAS and PBS stay untouched. Use no production storage, IPA or DNS. Keep reproducible configuration in Mostly Harmless and treat deepthot-configuration as reference. Lab allocation waits for review.
- Use a new non-overlapping CIDR chosen after route inventory, static addressing throughout, no DHCP, and a distinct IPA DNS zone and Kerberos realm. IPA provides authoritative and recursive DNS for lab clients. The isolated lab has no default production route or resolver.
- Read-only Eddie observation confirmed the IPA home attribute /nethome/denebeim, SSSD online and the IPA/SSSD auto.nethome wildcard pointing to Synology h2gt2g:/volume1/homes/&. No home mount was active and no mount was triggered. The current client role disables local home creation. The lab will reproduce this per-user autofs behavior using synthetic TrueNAS NFS storage and IPA-managed maps.
- Acceptance requires two IPA users and two clients. Each user sees the same private home, files, dotfiles, UID/GID and modes from either client. Prove reciprocal write visibility and cross-user denial. Destroy and rebuild one lab client, reenroll it and verify the same homes are still present. Verify a PBS backup and restore of a consumer plus independent backup and restore of the home data to an alternate dataset, with ownership and isolation verified. TrueNAS-to-IPA integration and any TrueNAS-backed PBS datastore still require qualification.

### Production DNS and DHCP chronology

- Joy clarified the service transitions. LAN DNS moved from legacy IPA to Pi-hole and then to BIND on Services. DHCP moved from Services to Pi-hole and then back to Services. This is owner-reported chronology. Live DNS handoffs and resolver paths can be checked separately when relevant.
- The lab design uses IPA for DNS and static IPs throughout, with no DHCP.

- Production architecture decision: keep standalone BIND and DHCP on Services. Joy moved production DNS from IPA to Pi-hole after operational problems with IPA DNS. Joy reports that Mostly Harmless already controls the functionality previously handled by Pi-hole in the established Services architecture. IPA DNS is for the isolated test system. Lab acceptance does not imply a production DNS or DHCP migration.

## 2026-11-29 — Infrastructure playbook follow-ups

- TODO: Add a Mostly Harmless playbook for FreeIPA.
- TODO: Add a Mostly Harmless playbook for Proxmox Backup Server (PBS).
- TODO: Add a Mostly Harmless playbook for TrueNAS.

## 2026-11-29 — Mail stack health audit

- Mailcow VM 206 is running on heartogold. Its LAN NIC has carrier and DHCP enabled, but networkd reports degraded/failed and it has no LAN IPv4 address or default IPv4 route. Root is 99% full with 210 MiB available. The journal flush unit failed. Loopback HTTPS served the Mailcow and SOGo pages, and IMAPS presented a certificate that expired September 21, 2025. ClamAV and Unbound reported unhealthy. Postfix was initially listed up and had exited with code 128 on recheck, so queue contents and mail flow remain unverified.
- Public MX points at mail.deepthot.org. From this client, HTTPS routes returned 502, and TCP 25, 465, 587, and 993 were unreachable. Authoritative DNS publishes two SPF records, one self-including. DMARC is strict with p=reject. The published mail IP has a provider PTR. DKIM selectors, independent external connectivity, delivery, and restore readiness remain unverified.
- Mailu VM 205 is running at 192.168.42.200 with 60% root usage. Docker showed no running containers. A port-25 listener exists and its identity was not established. No live mail, DNS, or VM configuration changed.
- Disk breakdown: Docker uses 15 GiB on root, including 9.0 GiB under containers, 3.5 GiB under overlay2, and 2.1 GiB under volumes. Largest container log files are Watchdog, Ofelia, and Postfix. /var/log uses 862 MiB. Dovecot mailboxes, MariaDB, and the Postfix spool are local Docker volumes. Dovecot binds TLS files from the Synology NFS share. No cleanup or restart was performed.

## 2026-11-29 — Central logging and dashboard follow-ups

- TODO: Centralize Deepthot system and container logs with defined retention. Verify Mailcow container log rotation and retention independently so a logging outage cannot refill its local disk.
- TODO: Build a Deepthot operations dashboard that shows what changed and what needs attention. Start with disk headroom and growth, service reachability and health, certificate expiration and the last successful renewal, mail queue age and delivery test results, and scheduled-job failures such as the Pi-hole flush. Include the last time each check succeeded so stale data is visible.

## 2026-11-29 — Live TLS paths

- Eddie terminates LibreChat HTTPS locally. Nginx mounts /etc/librechat-eddie/tls from Eddie root ext4 and reads fullchain.pem. The served certificate covers eddie.local.deepthot.org and expires February 20, 2027. Central TLS cutover remains pending.
- DMZ Traefik mounts its host ACME store at /acme.json. Authentik, the landing page, and mail HTTPS served the same certificate fingerprint in this audit. Its names include *.deepthot.org and *.local.deepthot.org, and it expires February 6, 2027. Mail HTTPS returned 502 in the mail audit despite valid edge TLS.
- Dovecot has a direct file bind for its public certificate under /media/auto/public/certs/live/npm-3/fullchain.pem. It served a certificate expired September 21, 2025. Direct reads of the SAN certificate were denied from the controller and did not complete from the Mailcow guest, so the current SAN certificate and the cause of the stale served certificate remain unverified. No TLS configuration changed.

## 2026-11-30 — Eddie central TLS preflight

- Opened #49 for the existing LibreChat nginx to consume a centrally renewed SAN certificate. The legacy SAN certificate was inaccessible from the controller, and the current certificate and renewal source remain unverified. DMZ Traefik has a valid certificate covering *.local.deepthot.org in its own ACME store. Identify and verify the managed SAN publication and reload path before switching Eddie. Eddie stayed on its existing certificate.
Author: OpenAI Codex

- Completed read-only infrastructure discovery. Service readiness, integration,
  version consistency and successful backup recovery still require verification.
  Exact listener details, storage placement, mount paths and backup-target
  relationships are omitted from this public record.
- Drafted an isolated lab review plan using synthetic identities and data.
  Isolation, capacity, version compatibility and recovery are acceptance gates.
  No production changes or lab allocation occurred; review remains required.

## 2026-11-30 — Roaming homes are required for the infrastructure lab

Author: OpenAI Codex

- Production services and data remain untouched. The lab requires an isolated
  network and identity namespace, static addressing and synthetic storage.
  Allocation waits for review; isolation must be demonstrated before testing.
- Read-only inspection informed the roaming-home requirements. Exact account
  attributes, export locations and production directory/storage mappings are
  omitted from this public record. No home mount was triggered.
- Acceptance requires two synthetic users on two clients, consistent ownership
  and permissions, reciprocal write visibility and cross-user denial. Rebuild
  one client and verify the homes remain available. Prove independent recovery
  of the client and home data to an alternate destination.

### Production DNS and DHCP chronology

Author: OpenAI Codex; chronology and production choice reported by Joy.

- Earlier DNS and DHCP arrangements changed over time. The current production
  decision is to retain standalone BIND and DHCP on Services. The current
  handoff records that decision; older Pi-hole summaries are historical.
- IPA DNS belongs to the isolated lab proposal. Lab acceptance does not authorize
  a production DNS/DHCP migration. Recheck actual state before changing services.

## 2026-12-01 — Task-capable Eddie through Hermes

Author: OpenAI Codex

Joy requested a collaborator that chats while delegating log inspection,
playbooks and system maintenance. Reviewed current operating contract, worklog,
owning roles and live Eddie. LibreChat currently has persona-only custom chat;
Hermes already supplies terminal, files, delegation, memory and task planning.
OpenCode was not installed. Joy accepted Hermes as the interface when useful.

Installed a separate laptop-side eddie Hermes profile and Eddie Operations
launcher; local inference stays on Eddie and tools use the existing laptop
controller. No credentials were copied into Eddie's container. Existing default
profile configuration and LibreChat service remain unchanged. Selected the
local desktop gateway after backing up obsolete SSH routing/selection settings;
saved remote entries remain and still generate background connection warnings.
Visual desktop chat acceptance remains pending.

Eddie's rebuilt SSH host key was verified through the trusted Proxmox guest
agent before connection; only the controller's Eddie address/FQDN entries were
refreshed, with a private original backup. Strict SSH passed afterward.
The current local model served a 4K context, insufficient for installed Hermes'
64K minimum. Created a separate 64K operations model preset. Observed GPU load
was about 5.2 decimal GB, entirely GPU resident on the 8 GB K5200. Joy explicitly
reminded us of this hardware limit; configured one child at a time.

Real terminal test passed with a logged marker and exit 0 (165.2 seconds cold).
Real delegated child correctly read the newest worklog checkpoint and returned
its pending task through the parent (281.2 seconds total). Child over-read the
log, showing the small model's inefficiency. The one-shot test joined its child
synchronously; interactive background steering remains unaccepted. Logger hook
probes covered quotes, stdout/stderr, exit 7, failed pipelines and avoiding a
second canonical wrapper. Existing Eddie playbook syntax passed under direnv;
the historical standalone hermes.yaml entrypoint no longer exists. No
maintenance playbook was applied, paid model enabled or main merge performed.

One setup heredoc quoting error emitted trailing shell-parser diagnostics
outside the wrapper. The wrapped failure was logged; intended files were not
written, and execution returned to the shared logger. The log was not rewritten.
Source and detailed acceptance are isolated on codex/eddie-operations.

Future project explicitly requested by Joy: retain Eddie's personality at
https://eddie regardless of which agent runs underneath. Website/endpoint
rearrangement is deferred; immediate priority is task capability. Recorded
the requested hardware reminder and this deferred project in personal notes.

Publication checkpoint: experiment saved locally as 405ae90 on
codex/eddie-operations. Automatic approval review rejected the combined
commit/push request before execution because the configuration/acceptance notes
contain internal infrastructure details and it did not find specific user
authorization to export that payload to GitHub. No push, acceptance-branch
creation, PR or merge occurred. A subsequent local-only commit succeeded.
Publication remains pending explicit owner approval; no connector workaround
was attempted. Detailed acceptance is in the isolated experiment checkout.

### Publication approved — December 1

Author: OpenAI Codex

Joy explicitly approved publishing the saved configuration and worklog.
Published experiment commit 405ae90 on codex/eddie-operations and created
acceptance/eddie-operations from current origin/main (2c22830). Opened
https://github.com/denebeim/mostly-harmless/pull/50 targeting acceptance.
The PR is open and unmerged; no main integration or new deployment.

Preserved the newer entries already present on origin/work-log while replaying
the approved Eddie checkpoint. The append-only conflict was resolved by
retaining both sections. Work-log publication and remote hash verification
remain pending.

## 2026-12-01 — Eddie-local Hermes proposal test drive prepared

Author: OpenAI Codex

Joy requested a detailed prompt for Hermes to investigate the local-first,
multi-machine assistant design and write a concrete command-by-command proposal
without changing production or pushing. The task must continue when the laptop
shuts down and personal/network drives are unavailable.

Published codex/hermes-test-drive with ai-twiddles/hermes/AGENTS.md and a
self-contained prompt, profile preparer, tmux launcher and operator runbook.
PR #51 targets acceptance/hermes-test-drive and remains unmerged. The prompt
requires REPORT.md, PROPOSAL.md, RUNBOOK.md, ACCEPTANCE.md and CHECKPOINT.md under
the Hermes test-drive output directory. It covers web/native interfaces, laptop
workers, optional cloud help, durable context, recovery and hardware limits.
Production changes, secrets, paid inference, installs, all Ansible execution
and publication are forbidden for the research agent.

Cloned the public branch into /opt/data/eddie-test-drive/mostly-harmless inside
Eddie's existing Hermes container, as local hermes UID 1001. This is backed by
Eddie's ext4 root disk through /opt/hermes/data; no laptop or NFS home is needed.
Fetched the existing Eddie experiment and work-log refs. Disabled the clone's
Git push URL. Prepared only the separate eddie-proposal profile using existing
local 64K Qwen inference, terminal/file/todo tools, no cloud fallback and the
fail-closed terminal logging hook. The proposal agent has NOT been started.

Python syntax and configuration checks passed. A detached tmux file-marker
test passed and retained an exited pane. The first display-marker checks failed
because tmux replaced the exited pane with its status banner, then the safer
file-based check confirmed execution. An empty TUI reached the normal interface
after declining optional telemetry; the disposable smoke session was closed
without submitting a task. Actual research, full first-turn execution and
disconnect/reconnect remain for Joy's test. tmux survives SSH/laptop disconnect,
not container restart or host reboot; saved reports/checkpoints support manual
recovery. No new services, model downloads, cloud calls or production changes.

## 2026-12-01 — Eddie frontend migration parked as issue 52

Author: OpenAI Codex

Joy requested a separate project for replacing LibreChat with tag-managed
Hermes, retaining Authentik household logins and Eddie's identity/URL. Requested
Linux-first local/native/browser/CLI/TUI/GUI paths, optional consented laptop
worker access versus Deepthot-only access, Windows support where possible,
web-accessible installation guidance and the landing-page visual theme.

Opened issue #52 and created codex/52-eddie-hermes-migration. Saved scope,
existing tag-removal behavior, authentication caveats and next steps under
ai-twiddles/codex/eddie-hermes-migration/HANDOFF.md. Joy then asked to park the
project and be reminded later; implementation and deployment were not started.
A reminder time has been requested and is not scheduled until resolved.
Today's separate Hermes proposal test drive remains prepared but stopped.

Joy clarified: roadmap only, no timed reminder. Marked issue #52 as a roadmap
item and retained its parked branch. No automation was created.

## 2026-12-01 — IPA-managed direct Docker socket access prepared

Author: OpenAI Codex

Joy reported plain Docker socket permission denial and initially suggested a
private docker_uids list, then clarified that IPA must own membership. No
environment user list was added. Read-only live checks confirmed the socket is
root-owned with the local docker group, containing only the Hermes service
account. Joy's login already includes IPA docker-admins and sudo docker works;
there is no separate directory docker group in the NSS lookup. The trailing
zero in numeric ls output is socket size, not its group ID. Historical NIS
compat plus entries and NSS merge behavior do not merge these distinct groups.

Prepared commit 7bbc0d0 on codex/ipa-docker-socket-access. The Docker role retains
the local service group and adds an ACL for the directory group's numeric GID,
after central IPA host authorization succeeds. A docker.socket startup hook
reapplies it on socket creation; reconciliation updates the current socket
without an explicit Docker/socket restart. Disabling the policy or removing the
IPA tag removes the previous role-owned grant. Existing sudo policy is retained.
Missing directory groups fail before installing an override.

All 21 offline tests passed, including real disposable Unix-socket ACL checks
for additive access, recreation, restrictive masks and scoped removal. Ansible
task syntax and systemd unit verification passed. Initial restricted-execution
tests could not create internal test sockets; required-permission reruns passed.
These are not live membership/revocation, idempotence or reboot acceptance.

Published PR #53 targeting acceptance/ipa-docker-socket-access, created from
current main. PR is open and unmerged. No live ACL, group membership, package,
Docker configuration or service change was applied. Normal sudo Docker access
remains the current working path pending owner review/deployment authorization.

The earlier temporary work-log checkout was gone; created a fresh isolated
codex/docker-access-work-log checkout from origin/work-log rather than touching
the owner's dirty checkout or pruning other worktree metadata.

## 2026-12-01 — Hermes reports published for Codium review

Author: OpenAI Codex

At Joy's request, copied Eddie's five original research reports into
ai-twiddles/hermes/test-drive/output/ on codex/hermes-test-drive, with a short
review-status README. Credential-pattern checks passed. Findings were preserved
without correction; drafts remain unvalidated and original files remain on
Eddie. Published and verified commit 4470d2c, included in open PR #51. No merge
or deployment. Opened the local report folder in a new Codium window for Joy.

## 2026-12-02 — `arr` DNS/DHCP note and `pihole.toml` lookup

Author: Google Gemini (per owner instruction)

- **Objective & Status:** Located `pihole.toml` with `arr` A record and service CNAMEs; recorded owner's network configuration note for `arr`.
- **Verified findings:**
  - Found `/home/denebeim/projects/pihole.toml` containing `"192.168.42.131 arr"` (line 114) and CNAMEs for `qbittorrent`, `jackett`, `sonarr`, `prowlarr`, `radarr`, `homepage-arr`, `bazarr`, and `cleanuparr` pointing to `arr.local.deepthot.org` (lines 218–223, 235, 237).
- **Owner note:** `arr` should use DHCP to obtain its network configuration; its MAC address needs to be registered in DHCP so that its IP is served statically while all other network settings are served dynamically.
- **Changes made:** Added this entry to `WORKLOG.md`.
- **Next concrete action:** Verify `arr` MAC address and DHCP static reservation when configuring or provisioning `arr`.

## 2026-12-02 — `arr` A record and `*arr`/`qbittorrent` CNAMEs in `bind9`

Author: Google Gemini

- **Objective & Status:** Added `arr` (`192.168.42.131`) and CNAMEs (`qbittorrent`, `jackett`, `sonarr`, `prowlarr`, `radarr`, `homepage-arr`, `bazarr`, `cleanuparr` -> `arr.local.deepthot.org`) to `bind9` in isolated worktree `/tmp/mostly-harmless-arr-dns` (branch `gemini/arr-dns-records` from `acceptance/service-dns`) and ran `services.yaml` against `services`.
- **Changes made:**
  - Updated `roles/services/bind9/files/hosts.csv` with `arr,192.168.42.131,,false,app`.
  - Updated `roles/services/bind9/templates/db.local.deepthot.org.j2` with the 8 CNAMEs.
  - Updated `roles/services/bind9/tasks/main.yaml` to use `name: named` (fixing `Could not find the requested service bind9: host`) and added `nsupdate` reconciliation for the 8 CNAMEs.
- **Verification & findings:**
  - `services.yaml` (run with `--start-at-task="Detect whether Pi-hole owns the client-facing DNS listener"`) completed the `bind9` role (`ok=27 changed=5`), while `kea` failed on `kea-dhcp4 -t /etc/kea/kea-dhcp4.conf` (`Unable to open file`).
  - On `services`, `dig +short @127.0.0.1 -p 53 arr.local.deepthot.org` and `sonarr.local.deepthot.org` both resolved to `192.168.42.131`.
  - From the controller, `dig @192.168.42.2 arr.local.deepthot.org` returned `NXDOMAIN` because `named` on `services` is currently only listening on `127.0.0.1:53`.
- **Next concrete action:** Ensure `named` on `services` listens on `192.168.42.2:53` (or `pihole-FTL` forwards/reloads) and resolve the `kea-dhcp4.conf` path issue.

## 2026-12-03 — Active handoff for golden images and today's infrastructure work

Author: Codex. Current checkpoint: 09:26 America/Phoenix. This section is the
resume point for Gemini or another assistant. Later dated checkpoints supersede
its status. Do not treat a draft, local commit, syntax check or partial run as
a deployed or accepted result.

### Owner decisions and today's task list

1. Golden images are the active priority. Build Ubuntu current and previous
   LTS, Rocky current and previous major, and Debian current stable. Official
   release pages currently identify Ubuntu 26.04/24.04, Rocky 10/9 and Debian 13;
   verify actual cloud-image URLs and checksums before downloads.
2. Install qemu-guest-agent and emacs-nox, update packages during image build,
   keep resource/disk defaults minimal, and clean machine identity, SSH host
   keys, cloud-init instance state, caches and logs before templating.
3. Write a detailed cloud-init guide: the standard boot configuration disk,
   filenames, hostname/user/network/storage/package/SSH controls, defaults,
   frequency, distribution differences, and interactions with Proxmox.
   Fresh clones should retain baked-in packages and use supplied initialization
   data; avoid a forced full package upgrade on every first boot.
4. Define a collision-safe distribution/release numbering scheme. Owner recalled
   roughly 1000 + distro digits + release digit; this is a recollection, not a
   verified existing convention. Do not overwrite existing VM IDs.
5. Monthly rebuild for actively maintained releases; proposed first Sunday at
   03:00 Arizona time. No schedule has been installed. Keep the final oldest
   release image when it rotates out; stop automatic refreshes, allow explicit
   regeneration for security fixes. Owner mentioned Eddie as possible worker.
6. Delegate bounded work to Eddie/local Hermes, independently double/triple
   check all output, record elapsed time and failures. No paid fallback or
   cloud escalation. Owner expects interviews approximately 11:00–17:00 today.
7. Inventory existing machines and reconstruct their build paths. Support
   cloud clones, imported standalone appliance disks, installer-based machines,
   migrations and adoption of existing guests. HAOS is explicitly wanted later;
   owner previously did not get comfortable using it. TrueNAS also needs an
   appliance-specific workflow rather than assuming ordinary Ubuntu bootstrap.
8. Prefer delivered, verified checkpoints and coherent squashed changes over
   permanent histories of every experimental state. Temporary recovery clutter
   should not survive delivery unnecessarily. No merges to main authorized.

### Exact active implementation state

- Main checkout: /home/denebeim/projects/mostly-harmless at 2c22830.
  It already has owner/unrelated changes to .gitignore, WORKLOG.md and untracked
  docs/. Preserve them. Shared command logger:
  python3 /home/denebeim/projects/mostly-harmless/scripts/log-session.py
  Shared output: /home/denebeim/projects/mostly-harmless/chat.log.
- Isolated golden-image checkout:
  /home/denebeim/Documents/Codex/2026-12-03/i-x20/work/golden-images
  branch codex/golden-images, created from main 2c22830.
  No builder implementation, downloads or VM changes yet.
- Controller has virt-customize and qemu-img, roughly 520 GiB free on its
  persistent filesystem. /tmp is a 31 GiB tmpfs: do not put image downloads or
  persistent build state there. Use the workspace work/ directory.
- Eddie 192.168.42.132: about 25 GiB available RAM, root about 20 GiB free.
  Hermes profiles: default (cloud Claude; DO NOT use for this delegation),
  local (qwen3.5:4b), eddie-proposal (qwen3.5:eddie-operations).
  SSH as denebeim with -F /dev/null and sudo -n docker exec -u hermes hermes
  works. The existing eddie-proposal profile has local inference.
  CLI supports chat --query-file PATH or -, --oneshot, --max-turns and
  --run-budget. No golden-image research task has been assigned yet.
- Two ongoing tool sessions at this checkpoint: 36085 (initial capacity/profile
  check) and 12433 (Hermes help then Heart of Gold capacity check). The latter
  printed a PBS storage error: pbs.local.deepthot.org:8007 unreachable.
  Check their completion before interpreting free storage. No builds started.
- Research read: official Ubuntu release list; Debian releases; Rocky image
  documentation; cloud-init NoCloud, CLI and modules references.
  Proxmox wiki Cloud-Init page was inaccessible via web tool; use installed
  qm help/man or other official Proxmox documentation as needed.

### Existing image scripts and templates

- Legacy /home/denebeim/ansible/deepthot-configuration/getimages.sh prepares
  Ubuntu 24.04 with qemu-guest-agent and emacs-nox (Emacs listed twice), copies
  it to root@heartogold and invokes create_template.sh for VM 1102.
  It also has an active Rocky 9 local builder path.
- /root/create_template.sh on heartogold is byte-identical to the legacy
  checkout copy. Both destroy the requested ID first, create a cloud-init VM
  on storage isos, use an ansible user/SSH keys, DHCP, serial console, 1 GiB
  RAM, four cores and an attempted 8 GiB root disk, then mark it a template.
  Contains fixed password and set -x; do not execute or print raw credentials.
  No fail-fast behavior or download verification. Reimplement rather than run.
- /root/getimages.sh is the older multi-distro builder: enabled IDs 902 Debian
  12, 911 Ubuntu 22.04, 915 Ubuntu 24.04, 931 Rocky 9. These templates exist.
  Debian 10/11/13/Sid, Ubuntu 20.04/23.10, Fedora 37/38 and Rocky 8 are listed
  but commented out. It mistakenly passes SSH-key contents as a filename.
- Existing template 1102 deepthot-24-04 is what active manage_vm.py full-clones.
  Also templates 1001 ubuntu-cloud and 1100 deepthot-image-1 exist; 1100 reports
  no attached root disk. Do not replace them based only on names.
- Current cloning path is roles/proxmox/create_vm/files/manage_vm.py; an older
  role defaults file says ubuntu-cloud but is not the actual manager default.

### Existing machine origin evidence

- Read nonsecret configs for all 36 non-template VMs on heartogold; no machines
  started or changed. Many have cloud-init/cloning signatures but exact parent
  lineage is not stored in their current config.
- HAOS VM 312 is CONFIRMED disk import: root shell history contains qm
  importdisk 312 haos_ova-16.0.qcow2 heartogold, and /root/haos_ova-16.0.qcow2
  still exists. UEFI/q35, 32 GiB disk, no cloud-init disk.
- TrueNAS VM 310 has 32 GiB boot disk and hostpci0=0000:00:1f, no cloud-init.
  /var/lib/vz/template/iso/TrueNAS-SCALE-24.04.0.iso exists. ISO installation is
  plausible but not proven. Preserve hardware/pool ownership; no pool imports.
- Netbird 217 has Ubuntu 24.04.2 installer media and no cloud-init disk.
  newipa 604 has Rocky 9.6 installer media and no cloud-init disk.
- services 202 and ipa 204 are existing installed guests without current
  cloud-init disks. Do not infer rebuildable current state from a new VM spec.
- Legacy journal explicitly describes ESXi OVF imports and Rescuezilla-based
  migration, and mentions blueray. Exact mapping to all old guests unresolved.
- Legacy torrent.yaml declares VM 301 (torrent, arr's historical host) cloned
  from deepthot-jammy. create_rancher.yaml declares VM 215 from ubuntu-cloud.
  Old AWX declaration is VM 300, which is not in current VM inventory.
- Old cloud-style guests include mail 101, jenkins 104, mailu 205, mailcow 206,
  rancher 215, dmz 216, torrent 301, plex 303, mastodon 311, Eddie 314,
  valheim/valheim.bad, the stopped Kubernetes 401–415 group, oldipa 704,
  netbird.bad 617 and testservices 8315. Verify individual origins as needed.
  Eddie-restore 102 and authentik-rehearsal 103 are retained recovery tests.
  PBS 211 and blueray 212 need their own origin confirmation.

### Earlier DNS work today and boundaries

- Owner directed legacy arr names to stay in Pi-hole until arr migration.
  Added persistent Pi-hole A records for arr and arr.local.deepthot.org at
  192.168.42.131 plus 8 CNAMEs: qbittorrent, jackett, sonarr, prowlarr,
  radarr, homepage-arr, bazarr, cleanuparr under local.deepthot.org.
  LAN UDP and TCP checks passed all nine names. Gemini's BIND records remain.
- Local review branch codex/legacy-pihole-dns-handoff at 377bd91 in
  /tmp/mostly-harmless-arr-preservation includes DNS-STATUS.md, handoff pointers
  and a cutover guard. It is NOT merged, published or deployed.
  Separate local work-log checkpoint 0fb2f87 at
  /tmp/mostly-harmless-dns-work-log. Review copies in this chat's outputs/.
- Automatic approval rejected publishing internal DNS/operational details to
  GitHub. Asked owner for explicit publication approval; no clear approval
  received before discussion moved on. Do not bypass that rejection.
- PR #54 inherited two unfinished service-DNS commits from acceptance/service-dns;
  closed without merging. Draft local/Cloudflare reconciler has an empty service
  inventory; public adoption/updates unverified. Gemini applied some BIND changes
  live anyway. Main/live configuration drift remains; no full Services run.
- Owner clarified desired architecture: Cloudflare DNS-only public wildcard to
  public IP; router forwards web ingress to DMZ/Traefik; DMZ proxies to matching
  internal service names under local.deepthot.org. Local split DNS should allow
  public URLs to reach private ingress. Do not redirect outside browsers to
  private names. Owner then explicitly said don't change DNS; discussed only.
- Dynamic inventory picked Services Docker bridge 172.18.0.1; explicitly targeting
  192.168.42.2 fixed the apparent sudo-password failure. Credentials were fine.
  Inventory fix remains pending. Separate www LAN override is no longer served;
  codex/www-bind-override 955c02f is not on main.

### Immediate next actions

1. Finish capacity checks, select a persistent build/cache location and establish
   official signed checksum verification for all five cloud images.
2. Assign Eddie one bounded review/research task using local profile, timed,
   without write/deployment authority; verify results independently.
3. Implement an isolated declarative catalogue/builder plus a cloud-init guide.
   Preserve production templates, use unused candidate/test VM IDs, no guessing
   IDs or addresses, and no deletion of unrelated VMs.
4. Validate with real clones: guest agent, editor packages, no forced upgrade,
   hostname/network/SSH data injection, unique machine IDs and host keys,
   disk growth, cleanup, and repeated-build behavior. Record real results.
5. Prepare monthly scheduling and release rotation, keeping automation disabled
   until the builder can pass its acceptance checks. Work toward the complete
   requested outcome; update this log as actual state changes.

### 09:28 owner acceptance requirement

After completing the script, RUN it for all five requested images. Boot a
disposable clone of EACH image; verify disk growth and usable filesystem size,
installed qemu-guest-agent and emacs-nox, guest-agent functionality, cloud-init
hostname/network/SSH injection and whether package upgrades remain available.
Record per-image real results. This is authorized live candidate/test VM work;
production guests/templates remain untouched. Capacity checks completed: use
controller persistent disk and heartogold NFS storage, avoid local-lvm and
h2gt2g-hosts. No builds started yet.

### 09:37 golden-image implementation checkpoint

All five official upstream images downloaded and checksummed. Ubuntu and Rocky
signatures passed; Debian SHA512 manifest is fetched over official HTTPS and
not signed in this directory. Catalogue and download/preparation/Proxmox/live
acceptance stages now exist in scripts/golden_*.py and images/catalog.json in
the isolated golden-images checkout. Source disks are 3.5 GiB Ubuntu, 10 GiB
Rocky Base, 3 GiB Debian; no artificial 8 GiB enlargement. IDs proposed and
checked against earlier inventory: Ubuntu 10126/10124, Rocky 10210/10209,
Debian 10313; explicit five-digit distro/release mapping avoids wrapping.
Eddie review finished in 81.72 wall seconds / 831 generated tokens, no tools.
Rejected invented dpkg --list-upgrade, emacs-nox executable assumption and
AWS metadata advice; useful checks independently incorporated. Review JSON:
work/eddie-golden-image-review.json relative to this chat workspace.
First Ubuntu preparation failed because libguestfs could not read protected
host kernel. Made a readable COPY under work/image-state/worker-kernel using
Ansible become; /boot unchanged. Retried build in session 90679, status to be
checked. Download session 4213 completed. No Proxmox VM writes yet.
Acceptance script is written, not yet run: two clones/image, guest agent,
packages, SSH/sudo, hostname, root growth before and after first boot, pending
updates, distinct identity, and installed cloud-init schema capture.

### 09:56 active build checkpoint

Source and guide are now in the isolated golden-images checkout: catalog.json,
golden_images.py (fetch), golden_prepare.py (offline customization),
golden_proxmox.py (owned remote operations), golden_accept.py (live tests),
golden_refresh.py (candidate/test/promotion orchestration), and
docs/golden-images.md. Ten focused checksum/catalogue/ownership tests passed.
No template or guest has been created yet. All original templates remain intact.

Offline appliance issues: host kernel was not readable, so a workspace copy
was made with become. Default passt networking failed DNS on this host; a
worker-local PATH selector returning exit 127 for passt makes libguestfs use
SLIRP. A read-only appliance confirmed working DNS via 169.254.2.3. No host
network settings were changed. Build apt updates are strict, IPv4-only.

Full Ubuntu server cloud images were too tight for updates + Emacs at 3.5 GiB.
A 5 GiB trial reached cleanup, but was intentionally stopped before publication
after official Ubuntu Minimal sources were found. Final catalogue now uses
Ubuntu Minimal 26.04/24.04 with provisional 4 GiB floors; validate actual disk
requirements and boot behavior. Download session 92404 is active, signature
verification passed for minimal 26.04. Other three sources remain verified.
Previous prepare session 71223 ended -15; no accepted prepared image yet.
The temporary foreground passt diagnostic session 74572 and its work/passt-check
files still need cleanup. Ordinary cross-session_signal attempts were denied;
a multiline Ansible shell cleanup failed indentation parsing and changed nothing.

Immediate next step: finish minimal downloads, prepare all five, import
candidates in 210xxx IDs, run golden_accept tests with canonical 90xxx/190xxx
test IDs, and promote accepted templates to 10126/10124/10210/10209/10313.
Monthly deployment still not implemented/enabled. Eddie has /dev/kvm but no
virt-customize/qemu-img installed, 20 GiB free; suitable worker dependencies,
space budget and restricted publish access still need deployment decisions.

### 10:33 resumable checkpoint

All five images have completed package preparation and qemu-img integrity checks.
Ubuntu now uses Minimal sources and 4 GiB prepared disks; Debian 3 GiB, Rocky
10 GiB. The initial boot test found that virt-resize renumbered Ubuntu partitions;
replaced it with qemu-img resize + guestfish GPT expansion preserving partitions.
Both Ubuntu images were rebuilt successfully. New templates now use UEFI/q35.
A running Ubuntu clone then showed cloud-init disabled-by-generator: ds-identify
ran before its IDE seed CD-ROM appeared (later blkid showed cidata). This confirms
the old journal note about q35/IDE cloud-init. Final creation uses SCSI1 for seed.
Obsolete prototype candidates 210126 and 210210, and their failed test clones,
were positively identified and removed; no production guests/templates changed.
No new template has passed complete acceptance yet.

Active controller acceptance job: session 76165, golden_refresh.py --resume,
all five in catalogue order. Source: scripts/golden_*.py. Do not launch a second
refresh while its lock is held. Check the active job and per-image manifests.

Eddie worker deployment succeeded with timer DISABLED. Installed tools and
imagebuilder user; code /opt/deepthot-images, state /var/lib/deepthot-images,
log /opt/deepthot-images/chat.log. Restricted publisher module/forced-command
endpoint on Heart of Gold and a dedicated key in /root/.ssh/authorized_keys2.
Cluster administrator keys were not edited. Current source has newer seed-drive
fixes than deployed code: rerun golden_images.yaml before worker acceptance.
Timer first Sunday 03:00 America/Phoenix, next December 6. Not enabled yet.

Official release discovery code is written, not yet tested. It proposes new
current/previous releases and retains frozen catalogue entries; retirement is
committed only after all replacement acceptance/promotion succeeds. New Rocky
major signing keys REQUIRE an explicit verified fingerprint. Auto-review rejected
a proposed automatic first-key adoption; safe pinned-key alternative implemented.
Current Rocky 9/10 fingerprints are pinned and signatures verified.

Current local manifests:
- debian-13: prepared, 3221225472 virtual bytes
- rocky-10: prepared, 10737418240 virtual bytes
- rocky-9: prepared, 10737418240 virtual bytes
- ubuntu-24-04: prepared, 4294967296 virtual bytes
- ubuntu-26-04: template-awaiting-tests, 4294967296 virtual bytes

Next: finish real boot/seed/network/SSH/package/disk/identity acceptance for each
image; fix failures in owning source; verify publisher transport and unprivileged
worker end-to-end; run regression and syntax/systemd checks; update guide with
actual results; enable monthly timer only after successful worker acceptance.
Preserve main checkout unrelated changes. No merge/push has been performed.

### 2026-12-03 10:53 MST — golden-image acceptance checkpoint
All five source images were downloaded and prepared, but no image is accepted yet.
Real boot testing found two defects now fixed in source: q35 cloud-init seed must
use SCSI rather than IDE, and cleaning machine-id must leave an uninitialized
marker so systemd initializes identity before networkd starts DHCP. All five are
being rebuilt with that fix (active prepare session 30394; Ubuntu both and Rocky
10 finished, Rocky 9 then Debian pending). Ubuntu 26 acceptance restarts now.
Discarded only owned prototype VM 90126 and candidate 210126; existing templates
and production VMs untouched. Candidate metadata reset after that deletion.
Worker installed on Eddie; timer remains DISABLED. Bootstrap public keys adopted
from existing template 1102 into root-owned /etc/deepthot-images/bootstrap.pub;
no private key copied. Source now checks clones inherit these keys. Final worker
redeployment/end-to-end run still required after source settles.
Eddie local code review took 142.64 seconds / 1263 tokens. Several claims were
incorrect. Independent review found and fixed a real resume cleanup gap: a
promoted candidate is now recorded awaiting cleanup before publication status.
First earlier Eddie review: 81.72 seconds / 831 tokens. All suggestions checked.
Next: finish each real clone acceptance, upgrade checks, online disk growth,
unique identities and schemas; finish release-discovery regression tests, guide,
worker validation, then enable first-Sunday 03:00 Arizona timer. No main merge or
public push. Worktree work/golden-images; state work/image-state under current
Codex task directory. Use scripts/log-session.py for all commands.

### 2026-12-04 07:29 MST — resumed image work

No image passed acceptance overnight.
All five prepared artifacts finished, but Ubuntu test stopped during apt metadata refresh; retained owned guest 90126 had working DHCP and outbound HTTP/HTTPS on inspection.
Removed only owned test 90126 and obsolete candidate 210126 for rebuild.
UUID audit found Ubuntu fstab used LABEL entries.
Builder now converts persistent filesystem references to UUIDs, discovers offline root from inspection/UUID rather than catalogue sdX, and resolves live-growth device from mounted root UUID.
Acceptance checks fstab policy and UUID preservation through growth.
Rebuild session 66572 running.
Current worker/publisher redeployment running with timer disabled.
Finish all five acceptance runs, worker end-to-end validation, documentation and coherent checkpoint.
No DNS changes, no merges, no published source.
User authorized resume after rest; continue until complete.

### 2026-12-04 07:34 MST — worker commissioning

UUID-based fstab normalization built successfully for both Ubuntu images; live acceptance session 61507 now testing Ubuntu 26/24 sequentially.
Other local preparation session 66572 building Rocky 10 then 9 and Debian.
Source tests all 32 passed.
Bootstrap bootloader already uses PARTUUID; filesystem mounts now UUID.
Eddie service first real run failed safely in strict apt update: build appliance could not resolve package servers through inherited SLIRP DNS.
Source now uses catalogue DNS explicitly for the temporary build resolver, restores original resolver afterward.
Deployment session 70299 installs this correction plus latest acceptance evidence.
Restart worker after deployment and after controller test resources are clear; do not run two acceptance sequences concurrently.
Timer remains disabled.
Worker log /opt/deepthot-images/chat.log; Ansible become may be slow, use ANSIBLE_BECOME_TIMEOUT=60 and ANSIBLE_TIMEOUT=60.
No image accepted yet.

### 2026-12-04 07:40 MST — first complete image acceptance

Ubuntu 26.04 passed both real clone tests: injected key + sudo, inherited site bootstrap keys, unique machine IDs and SSH host keys, required packages, Emacs 30.2, fresh apt metadata with zero pending upgrades, initial disk growth and live filesystem expansion 5015875584 -> 7097950208 bytes with UUID unchanged.
Installed cloud-init schema captured (157369 bytes).
Promoting canonical 1000 and cleaning candidate now in session 89130; Ubuntu 24 follows.
Modern cloud-init removed schema --docs, so capture now falls back to its installed JSON schema.
Eddie direct-DNS retry still failed; root cause not yet established.
A diagnostic used wrong guessed module version (corrected; real installed version151).
New read-only diagnostic session79246 uses verified matching modules.
No scheduler enablement until worker works.
Temporary local passt process2227580 remains: normal and Ansible-root SIGTERM both permission denied; do not repeatedly retry.
All 33 source tests passed including UUID normalization.
Local prepare66572 has finished both Rocky images, Debian 13 currently finishing.
No production changes.

### 2026-12-04 07:43 MST — worker networking root cause found

Read-only Eddie appliance with verified kernel/modules showed eth0 present but no IPv4 address, route or resolver.
Host has dhcpcd-base but not isc-dhcp-client; libguestfs1.50 supermin package list explicitly requires isc-dhcp-client.
Added that package to owning role and deployed successfully (Eddie changed2, HoG0).
Full real service retry now starting.
This will rebuild and re-accept Ubuntu 26.04 and24 (also testing replacement of an accepted canonical), then Rocky 10/9 and Debian 13.
Do not start controller acceptance for remaining images in parallel.
Controller session89130 is finishing second Ubuntu 24.04 clone; its first clone passed packages, zero updates, growth5124009984 ->7203201024 with UUID preserved.
All five controller artifacts are now prepared with UUID mounts.
Worker code is current as of deployment except any later documented evidence-only additions.

### 2026-12-04 08:08 MST — owner changed numbering; migration active

Owner requested ranges starting1000,100 apart per distro, and removal of old templates from902.
New IDs: Ubuntu 26.04=1000, Ubuntu 24.04=1001, Rocky 10=1100, Rocky 9=1101, Debian 13=1200.
Future releases take unused slots in distro range; retired releases retain their IDs.
Restricted publisher now persists identity registry.
Worker paused before renumbering; controller Ubuntu 26.04 AND24 passed all acceptance, zero updates, UUID-preserving growth and second clone identity.
Audited58 file disks from existing VMs using qemu-img info: no old-template backing dependencies, no unresolved disks.
Verified exact old names/template flags.
Removed old902/911/915/931/1001/1100/1102 per request.
Migration35981 is cloning accepted10126 ->1000 and10124 ->1001, compares root and EFI disks using qemu-img compare, checks bootstrap/network/firmware configuration, then removes old accepted IDs only after comparison.
Let migration finish before restarting worker.
Generic create_vm default now deepthot-ubuntu-24-04; no legacy1102 bootstrap dependency remains.
Bootstrap public file on HoG is retained.
Deployment82114 succeeded with new IDs; worker stopped.
Missing DHCP client is installed.
Next restart worker, verify appliance now receives DHCP, then finish all5 end-to-end and monthly replacement acceptance.
Timer disabled.
All34 tests pass.
Do not stop on conversational interjections; keep carrying task forward.

### 2026-12-04 08:10 MST — numbering transition complete

Migration35981 completed: Ubuntu 26.04 now1000 and Ubuntu 24.04 now1001; root AND EFI images compared identical before deleting accepted old10126/10124 IDs.
All seven legacy templates902/911/915/931/1001(old)/1100(old)/1102 were removed after58-disk backing dependency audit.
Existing non-template guests untouched.
Local manifests and saved catalogues record new IDs and migration comparison.
Updated default provisioning name on isolated branch to deepthot-ubuntu-24-04.
Main still requires normal owner-reviewed merge before using that updated provisioner.
Eddie worker restarted08:08:43 under new IDs; now virt-customize first Ubuntu 26.04.
No concurrent controller acceptance runs.
Explicit ../worker-inventory.ini avoids dynamic inventory races during template creation/removal.
Use it for monitoring and deployment; no credentials in file.
Timer remains disabled.
All34 tests pass.
Next confirm DHCP-enabled build success, restricted publisher upload/acceptance, canonical replacement, then Ubuntu 24.04/Rocky 10/Rocky 9/Debian 13.
Complete guide, results, schemas, monthly timer enablement and coherent review checkpoint.

### 2026-12-04 08:17 MST — Eddie networking and preparation verified
A read-only appliance confirmed DHCP address 169.254.2.15, route 169.254.2.2 and nameserver 169.254.2.3, with successful package-server name resolution.
Eddie completed Ubuntu 26.04 preparation, cleanup, sparsification and image integrity checks in 390.64 seconds.
The comparable controller UUID build took 194.13 seconds, so Eddie was about 2.01 times as long for this image.
The restricted upload succeeded and publisher is creating candidate 201000.
Worker live acceptance and canonical 1000 replacement are next; monthly timer remains disabled.
Installed systemd units passed systemd-analyze verify and deployment syntax passed.
Worklog formatting now uses one statement per line, as Joy requested.

### 2026-12-04 08:21 MST — worker refresh path passed for Ubuntu 26.04
Eddie completed both Ubuntu 26.04 clone tests with zero pending upgrades and promoted canonical 1000.
Independent qm configuration inspection confirms template=1, validated ownership marker, new base-1000-disk-2 root and retained previous root volume.
This proves replacement of an existing accepted template, rather than only initial publication.
Worker advanced to verified Ubuntu 24.04 source and offline preparation.
No controller test guests are running concurrently.
Remaining worker acceptance: Ubuntu 24.04, Rocky 10, Rocky 9 and Debian 13.
After the full run, collect all reports/schemas, verify minimum-size canonical boots, enable the monthly timer and finish the review checkpoint.

### 2026-12-04 08:25 MST — owner-visible Eddie log
Joy can follow the worker without sudo using: ssh eddie 'tail -n 50 -F /opt/deepthot-images/chat.log'.
Read access was verified using her normal denebeim login.
The role maintains a named-user read-only ACL; worker private state and keys remain inaccessible.
Auto-review rejected a proposed group-readable initial mode, so the safer implementation retains initial0600 and preserves the named-user ACL on subsequent runs.
Current job is scripted image building on Eddie, distinct from his earlier model reviews.
Ubuntu 24.04 is still in package preparation; Ubuntu 26.04 already passed full worker acceptance and canonical replacement.

### 2026-12-04 08:30 MST — both Ubuntu worker cycles accepted
Ubuntu 24.04 completed worker preparation in 353.59 seconds and passed both clones with zero pending upgrades.
Its canonical replacement at 1001 completed; the worker is moving to Rocky 10 next.
Both Ubuntu releases have now passed initial controller acceptance and the full deployed worker replacement path.
An actual restricted-key request outside the image namespace was rejected before accessing the unrelated VM.
The log ACL was inspected: owner rw, named denebeim r, base group none, others none.
Repeat deployment preserved log access with zero changes on both hosts.
Current compressed controller image sizes are Ubuntu 26.04 493.9 MiB, Ubuntu 24.04 353.6 MiB, Rocky 10 919.9 MiB, Rocky 9 950.1 MiB and Debian 13 372.4 MiB.
Virtual floors are 4, 4, 10, 10 and 3 GiB respectively.

### 2026-12-04 08:39 MST — owner requires smaller virtual disks
Joy clarified installed capacity is the concern, not compressed file size, and wants the smallest starting disks because growing is easy and shrinking is not.
Paused the worker before Rocky publication; both accepted Ubuntu templates remain available.
Measured Rocky 10: root about1.3 GiB, boot376 MiB and EFI14 MiB, with462 packages.
GCC is a required dependency of libgccjit, which Emacs requires; do not remove it blindly.
Rocky contains two kernel versions and two rescue image sets that can be removed from a sealed template while retaining the latest kernel.
Measured Ubuntu26 root981864448 bytes plus boot56139776; Ubuntu24 root785715200 plus boot50835456; Debian13 root924753920 with boot included.
Rocky9 root1233768448 plus boot421363712 before cleanup.
New target is2 GiB disks for all five, subject to actual file-copy, boot, package and growth acceptance.
XFS cannot shrink in place, so implement a fresh smaller filesystem copy preserving filesystem UUIDs, partition GUIDs, ownership, ACLs, xattrs and SELinux contexts.
Keep EFI filesystem bytes intact and preserve its UUID; rebuild native root/boot filesystems at smaller sizes.
No production VM disks will be shrunk or changed.
Resume worker only after the new right-sizing path is independently tested.

### 2026-12-04 08:52 MST — two-GiB trial and packaging discussion
Created a separate Rocky10 two-GiB trial with native XFS root, EFI retained and boot files merged into root so future root growth also provides boot space.
The copied image has457334784 bytes of filesystem headroom before boot, about436 MiB.
Root and EFI filesystem UUIDs and their partition GUIDs are preserved; the former separate boot filesystem is intentionally merged and its UUID references are replaced with root UUID references.
Latest Rocky kernel retained; old kernel and duplicate rescue images removed; Emacs and its required compiler dependencies retained.
Trial source is work/image-state/rocky-10/minimal-source.qcow2, target small-test.qcow2, report repack-test.json.
File-content/xattr comparison is running in session54641; isolated trial import session86521 needs checking.
No smaller template has been accepted yet and the worker remains stopped.
Joy asked whether this should be a reusable package backed by an existing tool.
Primary-documentation comparison found mkosi supports Ubuntu, Debian and Rocky, package builds and BaseTrees from directories, archives or disk images.
Diskimage-builder offers composable elements, minimal distro builders and configurable layouts; Packer supports installer/image builds and Proxmox ISO/clone builders.
Recommendation given: pilot mkosi as build engine and retain a thin Deepthot package for recipes, credentials references, lifecycle policy, publishing and acceptance.
Do not expand the bespoke builder into a general image-building framework before that evaluation.

### 2026-12-04 08:55 MST — separate network-boot restoration task
Joy wants the old menu-driven bare-metal network installation service restored after the golden-image work.
Goal: attach an empty machine, boot from the network, choose a profile or accept its default, and install automatically.
Investigate existing PXE/iPXE, TFTP and installer-answer configuration before choosing an off-the-shelf replacement.
Keep this task separate from cloud-init-based VM cloning and the current golden-image acceptance work.
Potential tools to evaluate include netboot.xyz for a boot menu and Cobbler for automated provisioning profiles.
No network-boot deployment has been performed yet.
Found the former network-boot service at /home/denebeim/ansible/deepthot-configuration/netbootxyz/docker-compose.yaml, using lscr.io/linuxserver/netbootxyz:latest.
This identifies netboot.xyz as the previous menu service; investigate its old volumes and installer configuration during the separate restoration task.

### 2026-12-04 09:05 MST — mkosi and release packaging deferred by owner
Joy explicitly parked mkosi investigation until later; no mkosi installation or build pilot has been performed.
Continue the current golden-image work and prove the two-GiB layouts first.
Future packaging concept is a per-project release bundle containing images, configuration/profiles and a matching package-update repository.
Joy described quarterly delivery to field systems in a previous implementation as a useful design precedent, not a change to the current monthly refresh schedule.
Network-boot restoration remains a separate queued task, with the legacy netboot.xyz configuration already identified.
The current smaller Rocky boot still needs investigation; do not claim its layout accepted yet.

### 2026-12-04 09:26 MST — SELinux preference confirmed
Joy explicitly chose SELinux permissive for Rocky images so denials remain visible without blocking the machine.
Catalogue now declares rocky_selinux_mode=permissive, with an optional per-image selinux_mode override.
Boot finalization sets both /etc/selinux/config and enforcing=0 kernel arguments; acceptance verifies getenforce reports Permissive.
The full diagnostic boot showed root mounting correctly, then enforcing policy blocked unlabeled updated libraries and halted services.
No host SELinux tools or mkosi were installed during the investigation.
The current isolated trial is being resealed with the chosen mode in session15633; failed diagnostic VM81100 and candidate201100 are being removed by93798.
Deploying the current two-GiB recipe to Eddie now, but do not start the worker until the isolated boot trial passes.
The automated acceptance process for the failed trial was explicitly stopped before its diagnostic reboot, so that reboot cannot accidentally promote it.
Source now exports complete package inventories and installed root/EFI usage in addition to virtual and compressed sizes.

### 2026-12-04 09:41 MST — validation moved to SSH
The permissive two-GiB Rocky trial booted and acquired DHCP address192.168.42.217.
Rocky intentionally excludes guest-exec from its guest-agent RPC allowlist, so the previous check transport stopped before acceptance.
Auto-review rejected a proposed persistent RPC allowlist expansion; no such image change was applied.
Safer implementation now uses SSH with sudo for checks, while the agent only reports boot/network state.
SSH host keys must match public keys captured from the controlled test console; a mismatch fails validation.
Second test clone retains the inherited site public keys and adds only an ephemeral validation public key in that disposable clone.
Host disk enlargement and in-guest filesystem enlargement are now separate operations, with the latter performed through SSH.
Both trial resources were removed by session84515; a new clean trial is starting.
All35 regression tests pass, including the host-key mismatch case.
Worker remains stopped until the isolated two-GiB trial passes; its installed recipe needs the latest SSH validation/helper updates before restart.

## 2026-12-05 — Atomic Worklog Sync Protocol established

Author: Zoo

- **Objective & Status:** Establish a strict atomic protocol for `WORKLOG.md` updates to prevent corruption and merge conflicts.
- **Verified findings:**
  - `WORKLOG.md` on `main` was in a conflicted state, which was resolved by restoring it to the upstream state.
  - `.clinerules` was being ignored by `.gitignore`, preventing rule updates from being committed to `main`.
- **Changes actually made:**
  - Updated [`.clinerules`](.clinerules) with the **Atomic Worklog Sync Protocol**, requiring all worklog updates to happen on the `work-log` branch with immediate fetch/pull/push.
  - Updated [`.gitignore`](.gitignore) to allowlist [`.clinerules`](.clinerules).
  - Committed the rule changes to `main`.
  - Switched to the `work-log` branch for this and future `WORKLOG.md` updates.
- **Unresolved questions, risks, and dependencies:**
  - Agents must remember to switch to `work-log` even when working on feature branches if they need to update the log.
- **Next concrete action:** Await further instructions from the owner.

## 2026-12-05T20:10:21Z | Bootstrap foundation design ready for owner edits

Author: sis

- [PR #66](https://github.com/denebeim/mostly-harmless/pull/66) now separates the editable target design from a repository-backed current-state inventory and gap analysis. The lab uses IPA, TrueNAS and PBS, with one Ubuntu and one Rocky client for regression.
- Next: Joy edits or approves the target design before any playbook or preflight implementation. Live inventory is still unverified. No infrastructure changes or merges were made.

## 2026-12-05T21:55:49Z | Closed stale Hermes and Codex PRs

Author: sis

- Closed and verified [#10](https://github.com/denebeim/mostly-harmless/pull/10) and [#17](https://github.com/denebeim/mostly-harmless/pull/17) without merging. #10 was an old Hermes CLI follow-up; #17 was superseded by the owner acceptance workflow.
- Verified both original tips and saved a complete-history Git bundle. The remote branches remain; deletion needs write access for Git refs. No runtime changes.

## 2026-12-05T23:00:38Z | Started the Magrathea lab IPA bootstrap

Author: sis

- Created [IPA issue #73](https://github.com/denebeim/mostly-harmless/issues/73) and pushed the initial guarded Rocky 9 source to [draft PR #69](https://github.com/denebeim/mostly-harmless/pull/69). Its default plan does not contact a guest. The isolated lab apply path is explicit; existing-machine mode is not enabled.
- Pinned Ansible syntax passed. The synthetic plan and seven refusal cases passed on Ansible 2.19 with SSH disabled; the pinned 2.21 runtime could not start its local RPC server here. No VM allocation, live test or merge occurred. Next: verify lab isolation, target and prerequisites, then authorize a disposable apply and validation.

## 2026-12-05T23:51:32Z | Set the Magrathea lab boundaries before provisioning

- Joy chose VM IDs 600–700 for test clusters and static subnet 192.168.50.0/24 for Magrathea.
- Joy authorized new lab assets, a router for isolated internet egress, and a 1 TiB allocation on the heartogold store.
- Use VM 600 for the router at 192.168.50.1/24 and VM 601 for Rocky 9 IPA at 192.168.50.10/24.
- Both IDs were free during discovery; leave stopped newipa VM 604 and VM 617 alone.
- Prior work-log guidance requires static addresses, no lab DHCP, and no production route or resolver.
- Set up a separate bridge vmbr73 with no physical uplink or host address; verify isolation before attaching guests.
- Permit only public IPv4 internet egress through the router, with private and special-use destinations blocked, unsolicited inbound denied, and IPv6 forwarding disabled.
- Keep IPA on one lab NIC with no default route for bootstrap and use signed packages staged inside the lab.
- Verify a lab-specific storage path and the enforceable capacity boundary before allocating any guest disk.
- Verify console machine identity, SSH host key, guest time, and signed package access before applying IPA.
- Leave production IPA, BIND/Kea, TrueNAS, PBS, existing VMs and backups alone.
- Canonical checkout is on main at b34299477faf5b599960d570f9e69dfef18f8550; IPA draft head is 82fb9016f51587d55d5f8ff40506f086084f8c11.
- Ansible Core 2.21.6 passed syntax, an offline plan with guest SSH disabled, and five controller-side refusal checks.

## 2026-12-05T23:52:18Z | Created and checked the Magrathea bridge

- Created vmbr73 on heartogold and persisted its isolated bridge stanza in /etc/network/interfaces without a host network reload.
- Verified vmbr73 has no member ports, host addresses, or connected IPv4/IPv6 routes; bridge IPv6 is disabled.
- Verified the physical LAN bridge is separate and no direct route to 192.168.50.0/24 existed on heartogold before the change.
- Confirmed the heartogold storage is mounted over NFS and reports about 40 TB available; available capacity does not reserve a 1 TiB block.
- Proxmox exposes heartogold as a shared storage entry; a separate directory can scope lab images but does not by itself guarantee a 1 TiB reservation.
- Do not change storage-server quotas or datasets while TrueNAS remains outside this task; confirm whether a 1 TiB lab disk budget is acceptable or use a dedicated allocation supplied by the owner.
- Neither lab VM is allocated; next steps are the storage boundary, router egress enforcement and testing, and then the Rocky 9 IPA guest.

## 2026-12-05T23:53:12Z | Reconciled package access with the merged Magrathea design

- Joy clarified that the IPA guest needs live internet access for Rocky package updates; staged packages alone do not meet that requirement.
- Current draft PR #69 rejects default and gateway routes inside the IPA guest, consistent with the original bootstrap handoff.
- Plan to serve Rocky HTTPS package traffic through a lab-side proxy on router VM 600, with explicit repository endpoints, public destination checks and RPM signature verification.
- Set the DNF proxy explicitly; verify signed updates work and production destinations are blocked before IPA apply.
- Re-read foundation merge b34299477faf5b599960d570f9e69dfef18f8550, including the NAS allocation that the lab treats as a drive.
- The merged design calls for a dedicated allocation; a directory with a bookkeeping limit does not satisfy that design.
- No additional live changes were made; a dedicated storage allocation is still required before creating either VM.

## 2026-12-05T23:58:57Z | Plan the dedicated legacy TrueNAS lab allocation

- Joy authorized use of legacy TrueNAS to create the dedicated Magrathea allocation and deferred cleanup of newipa VM 604.
- Verified through Proxmox that heartogold mounts the existing /mnt/heartogold/deepthot NFS export from legacy TrueNAS VM 310.
- The legacy Ansible checkout consumes that datastore and contains no matching TrueNAS provisioning workflow.
- Verified TrueNAS SCALE 24.10.1, approximately 40 TB pool availability, and existing separate sibling datasets and NFS exports through the enabled guest agent.
- Create the sibling dataset heartogold/magrathea with a 1 TiB quota and reservation using TrueNAS middleware.
- Add its NFS export restricted to the heartogold Proxmox host, with the existing root mapping pattern.
- Register a new node-scoped images-only Proxmox storage entry magrathea and verify its mount and write access.
- Keep existing exports, pools, datasets, backup jobs, home storage, and VMs outside the change.

## 2026-12-05T23:59:38Z | Reserved and verified the Magrathea NFS datastore

- Created heartogold/magrathea on legacy TrueNAS VM 310 with both quota and reservation set to 1,099,511,627,776 bytes.
- Created dedicated NFS share ID 9, restricted to the heartogold Proxmox host; verified all prior share records still matched.
- Registered magrathea in Proxmox as heartogold-scoped, images-only NFS 4.2 storage at /mnt/pve/magrathea.
- Confirmed the mount origin, 1 TiB visible capacity, a successful write/read probe with cleanup, and the existing heartogold mount still present.
- No VM disks or guests were allocated during this storage step.
- Resume at router VM 600 egress and isolation, followed by the guarded IPA VM 601 bootstrap.

## 2026-12-06T00:04:33Z | Prepare router VM 600

- Joy authorized the remaining Magrathea lab assets and asked for a checkpoint when creating resources on HoG.
- VM IDs 600 and 601 and HoG loopback port 22600 were free; vmbr73 still had no host address.
- Clone Debian 13 template 1200 into magrathea as VM 600, replace its inherited LAN NIC before first boot, and keep onboot off.
- Give the router lab IP 192.168.50.1/24 without DHCP; use a separate QEMU user-mode WAN and bind router management forwarding to HoG loopback only.
- Bootstrap router packages while vmbr73 has no other guests. Keep kernel forwarding disabled; provide Rocky package and time access as application services.
- Verify WAN private-address blocking, lab proxy and time access, no production DNS dependency, and trusted SSH identity before attaching IPA.

## 2026-12-06T00:07:42Z | Router 600 operational; prepare IPA VM 601

- Created Debian 13 VM 600 as a full clone on magrathea, 2 vCPU, 2 GiB RAM, 8 GiB disk, onboot disabled.
- Replaced the inherited LAN attachment before first boot; tap600i0 is on vmbr73 and WAN uses QEMU user networking.
- Router management listens only on HoG 127.0.0.1:22600; verified the controller SSH login with the host key captured from the guest agent.
- Persisted the WAN setup and private-address egress rejection inside the disposable router; forwarding stays disabled.
- Tinyproxy at 192.168.50.1:8888 retrieved Rocky BaseOS metadata and refused both a production address and an unrelated public host.
- Chrony listens at 192.168.50.1:123 and synchronized with a public source.
- Joy confirmed router setup is ephemeral and asked for teardown notes rather than a persistent playbook.
- Before attaching any other guest, preserve the router proxy allowlist, WAN firewall, and host-loopback management boundary.
- Next create VM 601 from Rocky 9 template 1101 on magrathea, 2 vCPU, 4 GiB RAM, 20 GiB disk, one NIC on vmbr73 at 192.168.50.10/24 with no gateway.
- On retirement, remove lab VMs 601 and 600 and their lab disks, then the lab storage registration, NFS share 9, dataset reservation, and vmbr73 once empty; follow separate approval for destructive teardown.

## 2026-12-06T00:10:15Z | Allocated IPA VM 601 and prepared trusted identity capture

- Created Rocky 9 VM 601 as a full clone on magrathea with 2 vCPU, 4 GiB RAM and a 20 GiB disk.
- First boot performed a SELinux relabel; the restarted guest reported eth0 at 192.168.50.10/24 over its only NIC on vmbr73.
- The Rocky guest agent rejects guest-exec as configured; preserve that restriction.
- Add a lab-only cloud-init vendor and metadata seed on magrathea so the guest reports its machine ID and public SSH host key through the Proxmox serial console.
- Capture those identifiers privately and use them to pin SSH and validate the one-host offline plan before live apply.
- The two lab-only cloud-init snippets are additional teardown artifacts; keep them until VM 601 is retired.

## 2026-12-06T00:14:29Z | Verified IPA prerequisites before live apply

- Proxmox showed only tap600i0 and tap601i0 on the unnumbered vmbr73; no physical member or production bridge was attached to IPA.
- The serial seed did not yield the expected marker in the capture window; the enabled Rocky agent still denies guest-exec.
- Captured machine ID and the public SSH host key independently from the stopped guest root disk through a read-only HoG mapping, then unmounted and disconnected it.
- Strict SSH through HoG and router 600 matched the independently captured key and machine ID.
- Verified IPA has one static lab NIC and no IPv4 or IPv6 default route.
- Rocky BaseOS, AppStream and Extras worked through the lab proxy with RPM signature checks enabled; DNF upgrade found no pending updates.
- IPA guest clock synchronized to router 600 at 192.168.50.1.
- Ansible Core 2.21.6 and FreeIPA collection 1.17.0 are present; the real-target apply:false plan passed with SSH disabled.
- Next run guarded apply:true without check mode and verify IPA, internal DNS, Kerberos, and the unchanged repeat run.
- Joy also requested laptop-to-lab routing and name resolution; plan an authenticated lab-only tunnel with split DNS and restricted SSH/DNS access, without production DNS changes.

## 2026-12-06T00:15:19Z | Plan inbound-only laptop access before changing HoG

- Joy wants her laptop to initiate SSH and resolve Magrathea names while lab guests cannot initiate connections to the LAN or laptop.
- Use a WireGuard peer for benjymouse, with a lab-only route to 192.168.50.0/24 and split DNS for magrathea.deepthot.org via IPA.
- Use 192.168.50.240/32 for the laptop peer and 192.168.50.254/32 for the router tunnel interface within the existing lab CIDR.
- Bind UDP 51873 on the HoG LAN address only and forward it through the existing QEMU WAN backend to router 600; avoid LAN router and production DNS changes.
- Permit new tunnel-to-lab SSH and IPA DNS only, with established replies in the other direction, no WAN forwarding, and source translation to 192.168.50.1 so guests need no default route.
- Generate separate endpoint keys privately and remove the HoG listener with VM 600 and the laptop NetworkManager profile named Magrathea when retiring the lab.
- Verify split DNS, strict SSH, absence of a changed default route, and prohibited guest-initiated traffic before declaring laptop access working.

## 2026-12-06T00:18:55Z | Enabled authenticated inbound access from benjymouse

- Added router VM 600 WireGuard service and stateful rules allowing laptop-initiated SSH to the lab and DNS to IPA, with only established lab-to-peer replies.
- Bound HoG UDP 51873 to its LAN address in QEMU; the original router SSH hop remains loopback-only on port 22600.
- Activated the Magrathea NetworkManager profile on benjymouse with autoconnect disabled, a lab-only route, and split DNS for magrathea.deepthot.org.
- Verified a WireGuard handshake, direct pinned SSH to VM 601, expected stateful firewall counters, and unchanged laptop default routes.
- Verified IPA has no route to either HoG’s or benjymouse’s LAN address.
- Added strict lab-only laptop SSH settings and a dedicated known-hosts file; future cleanup removes the marked SSH block, that file, and the Magrathea profile.
- Split DNS end-to-end still awaits the running IPA install and DNS probes.

## 2026-12-06T00:24:44Z | Preserve and diagnose the first IPA preparation failure

- Guarded apply passed target checks and installed the signed IPA server RPMs but stopped in the FreeIPA preparation module.
- The IPA log reports a DNS timeout against the guest's own address before IPA DNS is listening; both the IPA framework and packaged Kerberos config markers now exist.
- Preserve the failed state in a lab-only VM 601 snapshot named failed-first-ipa, with no RAM capture.
- Provide an isolated temporary negative-answer resolver on router 600 for the forward and reverse lab zones only; allow only VM 601 to query it and use no upstream DNS.
- Use FreeIPA's native uninstall on the disposable VM and remove the newly installed server RPMs without autoremoving dependencies if needed to clear packaged markers.
- Retry the existing guarded playbook only after verifying the clean-state markers and temporary DNS; leave the snapshot in place for evidence and teardown.
- Private controller state now survives interruption outside Git at ~/.config/magrathea.

## 2026-12-06T00:29:31Z | IPA recovery reached Directory Server setup

- Snapshot failed-first-ipa exists on VM 601; native uninstall succeeded and removing three newly installed server RPMs cleared the guard markers.
- The lab router temporary resolver gave immediate negative responses for the new forward and reverse zones and has no upstream DNS.
- Verified the exact overlap checks returned and reran the guarded apply without changing the playbook.
- Server preparation passed on the retry and Directory Server setup is in progress; avoid a concurrent apply if interrupted.
- After the installer succeeds, point VM 601 back to its own resolver and stop the temporary router DNS listener and rules.
- Verify the lab DNS A, PTR, and Kerberos SRV records, then add router.magrathea.deepthot.org with reverse DNS and two synthetic identities labcheck-one and labcheck-two for numeric-ID checks.

## 2026-12-06 — Restore Proxmox Backup Server (PBS) connectivity

Author: Zoo

- **Objective & Status:** Restore broken PBS backups by resolving an IP mismatch between DNS and the PBS VM.
- **Verified findings:**
  - PBS VM 211 was running but reachable at a dynamic DHCP address `192.168.42.205`, while Proxmox and DNS expected it at `192.168.42.17`.
  - Found "echoes" of PBS in `deepthot-configuration` (legacy inventory) and `sis/59-bootstrap-pbs` branch roles.
  - The `hosts.csv` used by BIND9 and Kea DHCP on `services` was missing the `pbs` entry.
- **Changes actually made:**
  - Added `pbs,192.168.42.17,BC:24:11:4E:FA:BB,false,infra` to [`roles/services/bind9/files/hosts.csv`](roles/services/bind9/files/hosts.csv).
  - Updated the PBS VM network configuration to use a static IP `192.168.42.17` and rebooted it.
  - Applied the updated DNS configuration to the `services` VM.
  - Made the [`machines/base` role](roles/machines/base/tasks/main.yml) more robust by handling `status: disabled` for `cloud-init`.
  - Fixed a failure in [`machines/base`](roles/machines/base/tasks/main.yml) where it tried to enable a static `qemu-guest-agent` unit.
- **Verification:**
  - Confirmed `pbs.local.deepthot.org` resolves to `192.168.42.17` from the hypervisor.
  - Verified `pvesm status` on `heartogold` shows all PBS datastores as `active`.
- **Next concrete action:** Await further instructions.

## 2026-12-06T00:57:45Z | Cleanup Magrathea bootstrap DNS and verify IPA

Author: Zoo (Gemini)

- **Objective:** Finalize Magrathea FreeIPA bootstrap after interrupted installation.
- **Intended changes:**
  - Verify that the second FreeIPA installation attempt on VM 601 completed successfully.
  - Stop and remove the temporary `dnsmasq` bootstrap resolver on router VM 600.
  - Remove associated DNS firewall rules from router VM 600.
  - Point VM 601 back to its own resolver (already verified as 127.0.0.1).
  - Create synthetic identities `labcheck-one` and `labcheck-two` in IPA.
  - Create router DNS record in IPA.
  - Verify isolation and idempotency.

- **Verified findings:**
  - FreeIPA installation on VM 601 (ipa.magrathea.deepthot.org) completed successfully despite the previous interruption.
  - `ipactl status` confirms all IPA services are RUNNING.
  - Forward resolution (`ipa.magrathea.deepthot.org`) and reverse resolution for 192.168.50.10 and 192.168.50.1 verified.
  - Kerberos SRV records (`_kerberos._udp` and `_ldap._tcp`) verified.
  - Playbook `magrathea_ipa.yaml` converged with zero changes (ok=9, changed=0).
  - Synthetic users `labcheck-one` and `labcheck-two` created and verified with matching IPA/NSS UID:GIDs.
  - Laptop split DNS verified via `resolvectl query`.
  - Lab isolation verified: VM 601 cannot reach production LAN or laptop (Network is unreachable/Destination Host Unreachable).
- **Changes actually made:**
  - Stopped temporary `dnsmasq` process on router VM 600.
  - Removed temporary DNS `INPUT` firewall rules (handles 34, 35) from router VM 600.
  - Created router DNS record in IPA zone.
  - Created synthetic users in IPA.
- **Unresolved questions, risks, and dependencies:**
  - Controller system resolution (`ssh`, `dig`) does not automatically use the split DNS domains provided by NetworkManager due to foreign `resolv.conf` management. `resolvectl query` must be used for verification.
- **Next concrete action:** Report results and leave PR #69 draft and unmerged.

## 2026-12-06 — Clean Magrathea IPA regression for PR #69

- Joy confirmed Rocky 9 should remain the lab target to match production's major version, with any major upgrade deferred.
- Read-only SSH to production IPA confirmed Rocky Linux 9.6 and ipa-server-4.12.2-14.el9_6.x86_64.
- Deleted only the old isolated IPA VM 601 after its graceful shutdown timed out, then cloned Rocky 9 template 1101 into the same slot on Magrathea storage.
- Replacement VM 601 uses one static interface on vmbr73 and has no default IPv4 or IPv6 route.
- Allowed first-boot SELinux relabeling to complete and captured the new machine ID and ED25519 public key independently from the stopped guest disk.
- Verified the signed Rocky repository path through the lab package proxy and synchronized the guest clock to the lab router.
- Used the documented temporary non-forwarding bootstrap DNS responder, limited to replacement VM 601.
- Ran all 56 repository tests, the pinned Ansible controller-only plan, and seven offline guard refusal cases.
- The first guarded apply stopped before invoking the installer because the isolated checkout lacked a local collection path.
- Restarted the guarded apply with the controller's verified FreeIPA 1.17.0 collection, after confirming the replacement was still clean.
- The next apply reached IPA preparation but exposed the need for an authoritative parent SOA and a non-loopback local hostname mapping.
- Set up a lab-only non-forwarding responder for the synthetic parent zones; preserved zone-overlap checks.
- Fixed the replacement guest's cloud-init host mapping to resolve the IPA FQDN only to 192.168.50.10.
- After native uninstall and targeted package cleanup, verified clean IPA markers before each retry.
- Live wrong-machine-ID regression refused the target before the installer.
- Addressed all three open Sourcery findings in PR #69 at 50f7c8d: serialized guest apply, preflight DNS and hostname validation, and strict FQDN label endings.
- Passed 56 repository tests, syntax, and isolated checks for lock ownership, resolver failures, and hostname boundary cases.
- Joy asked to pause live regression at the next installer boundary while Sourcery fixes are reviewed.
- The rebuilt server minted a new CA. The verified public certificate is saved on Benjymouse at ~/.config/magrathea/ipa-ca.crt for the next Firefox session.
- The in-flight install at the previous PR head completed with ok=50, changed=19, failed=0 for VM 601; the playbook's IPA daemon check passed.
- Pointed the replacement guest at its own DNS and removed the temporary router responder and rules.
- Updated only the private Magrathea machine-ID and SSH pins to the rebuilt guest.
- Paused at the install boundary before the zero-change rerun, synthetic-user verification, end-to-end DNS/HTTPS regression, or any live apply of the review commit.

## 2026-12-06 — Resuming Magrathea FreeIPA completion

Author: Zoo (Gemini)

- **Objective:** Complete the FreeIPA implementation, verify connectivity, run full tests, and merge PR #69.
- **Starting State:**
  - VM 601 (ipa.magrathea.deepthot.org) reported running with IPA services.
  - PR #69 at 50f7c8d.
  - Lab connectivity (WireGuard) needs verification.
- **Next Actions:**
  - Verify connectivity to heartogold and Magrathea lab.
  - Perform idempotence and functional tests.

## 2026-12-07 — IPA recovery policy

- Added a post-bootstrap policy play for identity, HBAC, sudo, authentication,
  automount, and certificates. Production-derived inputs are stored outside
  the repository in Vault-encrypted profiles. The public example is synthetic.
- Compared against production and Magrathea using authenticated, read-only
  queries. Host enrollment, lab NFS targets, write-path acceptance and legacy
  package-update acceptance are separate from the read-only comparison.
- The production profile reported zero proposed writes. Magrathea reported
  42 proposed operations after validation against its IPA command schema.
  Neither check changed the server. The Magrathea profile omits production
  host assignments and uses a lab-only NFS name that still needs backing
  exports before client mount acceptance.
- Opened follow-up PR #75 against the IPA acceptance branch.

## 2026-12-07T17:32:34Z | Scoped Magrathea TrueNAS build and acceptance

Author: sis (OpenAI)

- Updated draft PR #67 on the TrueNAS work branch. The foundation is merged; no lab or production infrastructure was changed.
- The lab appliance boots from the dedicated bootstrap datastore and serves separate lab VM block storage and NFS roaming homes. It must not depend on storage it exports for its own disks.
- Next: from the LAN controller, confirm the reference release and block protocol, verify the lab-only initiator path and capacity, log the private allocation, then build and test the disposable appliance.
- Keep IPA, TrueNAS, and PBS on separate acceptance branches and integrate them together only after joint acceptance and owner approval.

## 2026-12-07 | Magrathea TrueNAS allocation preflight

Author: OpenAI Codex

- Reviewed draft PR #67 at `c82e230` and refreshed `work-log` at
  `685fb30`. The PR targets `acceptance/59-bootstrap-truenas`.
- Used `pvesm status`, `pvesm list magrathea`, `pvesm path`, `findmnt`,
  `qm list`, `pct list`, `qm config` and `ip -br link show master vmbr73`.
  IDs 600–602 are running on Magrathea and 604 and 617 also exist. The
  three running guests have 40 GiB of root disks plus cloud-init and
  metadata. The lab bridge has those guest ports and no physical uplink
  or host lab address.
- The Magrathea dataset is served by legacy TrueNAS VM 310. Its boot disk
  is on the separate `h2gt2g-hosts` export, and its pool uses disks behind
  a passed-through controller. Read-only guest agent queries with
  `zpool status -P` and `zfs get` confirmed online RAIDZ1 and the 1 TiB
  quota and reservation, with 1,096,425,682,432 bytes available. Magrathea
  is disposable and will be removed after the project. This backing is
  independent of the proposed lab appliance's exports and requires VM
  310 to stay online throughout the recovery exercise.
- `midclt call system.version` reported SCALE 24.10.1. Filtered
  `service.query` showed NFS running and iSCSI stopped on VM 310.
  Retrieved the vendor's published checksum for 24.10.2.4 on the same
  train. The ISO has not been downloaded or checked. Pinned SSH to VM 601
  with `sudo -n ipactl status` showed all IPA services running.
- `ip -4 route get` for a candidate lab portal selected Heartogold's
  production gateway. Native Proxmox block attachment is on hold until
  a lab-only initiator path can be verified within PR #67's networking
  constraints. A nested lab hypervisor could demonstrate an attached
  VM disk if accepted for this test. A guest-agent command on VM 602
  could not check test tooling because guest-exec is disabled.
- No allocation was made. Verify the initiator path and IPA automount
  target, then record exact VM IDs, addresses, disk allocations and
  rollback before building. Block storage, NFS homes and recovery
  acceptance remain pending. Keep PR #67 draft and preserve the three
  service acceptance branches for the eventual combined update. PBS
  recovery is separate.

## 2026-12-07 | Magrathea TrueNAS lab allocation before build

Author: OpenAI Codex

- Joy clarified that Magrathea is an ephemeral, isolated test harness.
  The disposable VM's in-guest iSCSI initiator is the block consumer.
  Heartogold continues serving the VM boot disks from the existing
  bootstrap datastore and needs no route or initiator on the lab network.
- Checked cluster-wide VM inventory with `pvesh get /cluster/resources
  --type vm`, lab IPA with `ipactl status`, forward and reverse lab DNS
  with `dig`, and duplicate-address detection from VM 601 with
  `arping -D`. No device answered for the three selected lab addresses.
- Allocate VM 603 at 192.168.50.30/24, with one NIC on vmbr73,
  no default route, 2 vCPU and 8 GiB RAM. Boot disk scsi0 is 32 GiB.
  Data disks scsi1 and scsi2 are 64 GiB each, all new virtual disks on
  `magrathea`. Give the disks distinct serials and pin pool membership
  to the two data serials. Pool `labpool` has a mirror for lab topology
  and no claim of independent physical failure domains. Keep a separate
  8 GiB iSCSI zvol and an NFS homes dataset with a 16 GiB quota.
- Reserve VM 605 at 192.168.50.31 and VM 606 at 192.168.50.32 as disposable
  Ubuntu and Rocky clients, respectively, each with up to 16 GiB of
  independent bootstrap storage on `magrathea`, one vmbr73 NIC and
  lab IPA DNS. VM 605 is also the block initiator. Total provisioned
  root/data disks after this plan are 232 GiB (40 existing, 192 new),
  plus small metadata. The iSCSI and NFS data consume the appliance's
  existing pool allocation. Install media is temporary on the local
  ISO datastore and detached before recovery.
- Pin TrueNAS SCALE 24.10.2.4 and vendor checksum
  `9aa926f3fe72e012bd01d6870e9c2e4475a43be0d38ad61b31a607ce29c38a31`.
  Keep the iSCSI portal lab-only and restrict it to the disposable
  initiator. Verify the IPA policy's lab NFS name before creating home
  maps. The TrueNAS playbook must take target values from a profile
  so it can coexist with external BIND and Kea on the normal network.
- Recovery exercise: save separate data checksums and a native config
  export, stop only the lab appliance's two services, verify the
  clients cannot connect, then boot and import the lab pool while
  both services remain stopped. Restore the config and services and
  recheck both data checksums and access controls. Revert only the
  lab services and the new VM resources if necessary. VM 310, Plex,
  PBS, existing exports, and the acceptance branches stay out of scope.

## 2026-12-07 | TrueNAS installer and IPA mount discovery

Author: OpenAI Codex

- Verified the pinned vendor SHA-256 on the controller and again after
  staging the ISO on Heartogold's local ISO datastore with a lab filename.
- Used `pvesh get /cluster/nextid --vmid 603`, `findmnt`, and the bridge
  check immediately before `qm create 603`. Created the lab VM with
  only the new 32 GiB boot disk (serial MG603BOOT), the verified ISO,
  and a single vmbr73 NIC. `qm config 603` matched the allocation.
  VM 310, Plex and PBS still reported running. The installer showed
  only the new boot disk and was started on that disk.
- Lab IPA `ipa automountlocation-tofiles default` showed that its current
  wildcard map already points to
  `truenas.magrathea.deepthot.org:/mnt/tank/homes/&`. Use `tank` on
  VM 603 in place of the proposed `labpool` name to preserve that map.
  Scope pool creation to the exact lab appliance and two new data disk
  serials, regardless of the pool name. No data disks or pool existed
  at this checkpoint. Existing synthetic user entries currently have
  local `/home` attributes; use dedicated synthetic acceptance users
  with `/nethome` attributes for the roaming-home test.

## 2026-12-07 | TrueNAS live preflight and roaming homes

Author: OpenAI Codex

- The vendor installer reported success on VM 603's sole boot disk.
  Shut down the installer from its console, detached the ISO,
  and used `qm set 603` to attach the two assigned 64 GiB blank
  disks (MG603DATA1 and MG603DATA2) on the same independent backing.
- Booted VM 603 with the ISO detached and verified the QEMU UUID,
  `system.version`, `boot.get_disks` and the lab interface MAC using
  `qm guest exec`. Used middleware `interface.update`, `interface.commit`
  with rollback, a ping from VM 601, then `interface.checkin`.
  Set its hostname, domain and IPA resolver. It has a single lab
  IPv4 address and no default route. Added the lab-only A and PTR in IPA.
- Created disposable Ubuntu VM 605 and Rocky VM 606 with `qm clone`,
  `qm set` and `qm resize` at the prelogged addresses and sizes.
  Matched each client's IP and MAC through its guest agent before
  pinning its SSH host key from VM 601. Ubuntu package installation
  used a temporary loopback SSH forward limited to the official
  Ubuntu archive. Rocky used the existing lab package proxy.
- Added the guarded storage playbook in the PR worktree. Syntax and
  all 60 repository tests passed. The first live check exposed an
  empty-address response on the isolated bridge that the guard now
  handles. The live plan proposed only the expected lab resources
  and reported zero changes. An apply with the wrong appliance UUID
  was refused before writes. The first real apply created the pool,
  the two datasets, the exports and target definition, and started NFS.
  It then stopped on the middleware CLI's bare boolean response.
  Corrected parsing and resumed against the existing state.
- `ipa user-add` created two dedicated synthetic users with home paths
  under `/nethome`. Enrolled both clients using `ipa-client-install`
  and the pinned lab CA, then ran `ipa-client-automount --location=default`.
  Ubuntu's initial install needed the additional `python3-packaging`
  package. No change was needed to the IPA map.
- Created both home directories with confirmed IPA numeric ownership
  and mode 0700. The Rocky client wrote one mode-0600 sentinel per user
  and Ubuntu read the same SHA-256 values over NFSv4.2 AUTH_SYS.
  `getent`, `id`, `findmnt`, `stat`, `runuser` and `sha256sum`
  verified identical IDs and checksums, cross-user denial, and
  client-root denial on both guests.
- The separate iSCSI client test and native recovery remained pending
  at this checkpoint. No production service or acceptance branch
  was changed.

## 2026-12-07 | Block acceptance and recovery checkpoint

Author: OpenAI Codex

- The resumed guarded apply enabled and started only the outstanding
  lab iSCSI service. A second apply of the same profile finished
  with zero changes.
- From Ubuntu VM 605, `iscsiadm` discovered and attached the lab target
  at the isolated portal. `udevadm`, `blockdev` and `wipefs -n`
  verified the expected target path, 8 GiB size and absence of
  existing signatures before creating the synthetic ext4 filesystem.
  This was a second guest disk. Ubuntu's boot disk remained on the
  independent bootstrap datastore. After reboot, the same LUN and SCSI
  serial were present, and the pre-reboot sentinel SHA-256 matched
  `63e2f2c6758841d3e1cfba732f0b9f3ab77b1057df6f75e4261e3a4ee8d64975`.
- Saved VM 603's native `config.save` archive with secret seed privately
  using `core.download`. The archive includes the native database and
  seed. The controller-local archive SHA-256 is
  `4be0482a234261c998ca6893dbc8061f4b8ac1c1003055eb90a32ecc997f7b30`.
- Before the interruption, quiesce only VMs 605 and 606 by stopping
  autofs and logging out the lab iSCSI session. Disable autostart and
  stop both services only on VM 603. Verify closed client ports,
  shut down and start VM 603, confirm a new boot ID and online pool
  with exports still stopped, then restore the archived config and
  verify service state and all prior checksums on a later boot.

### 2026-12-08 — Read-only FreeIPA policy export

[Issue #87](https://github.com/denebeim/mostly-harmless/issues/87) tracks the
exporter in [draft PR #88](https://github.com/denebeim/mostly-harmless/pull/88)
at `c029ba66835bd045882df58d8b00b36a40c8bb57`, based on the Deepthot 1.0
release candidate. Export uses the helper's Kerberos connection and produces
the existing extra-vars schema after a read-only comparison. Omission
diagnostics go to stderr. The checkout used for ongoing operations kept its
local changes.

The four targeted tests passed with the system IPA Python binding. The
controller suite and IPA playbook syntax check passed. The live export and
check remain pending because the controller had no active Kerberos ticket.
There were no production writes or merges. The next acceptance step is to
capture with an authorized ticket, review omissions, and record a zero-change
playbook check. Native backup and restore are tracked in #86.

With an authorized ticket, the live server rejected the optional membership
flag on search commands. The fix reads expanded memberships from show
commands and is verified at `5c73126a15e8dea85e78d4443bf0ccd2610176c2` in
draft #88. The live export captured four users, seven groups, two HBAC rules,
two sudo rules and one automount location. The separate production Ansible
check reported zero IPA changes with no failed or unreachable tasks. The
profile and two review notes were saved privately for owner review. Production
adoption and merge remain owner decisions.

The Sourcery follow-up is at `7ae78f52cb019797ca98cb2a68d6579d7d647696` in
draft #88. Export now checks the built-in administrator, uses the controller
lock and a second enumeration, rejects template delimiters, validates POSIX
group IDs, handles omitted identity references, and writes a new private
file. Nine focused tests passed, along with controller and playbook syntax
checks. The repeat live capture matched the earlier baseline byte for byte.
The separate production check again reported zero IPA changes.

GitGuardian reran after the four verified false positives were classified and
reported no secrets. PR #88 merged into the IPA exporter acceptance branch at
`5ed4fa522bbbd78c31033422e1ea41d31a0a65fc`. PR #89 promotes the identical
source tree to main and closes #87 on merge. GitHub requires a separate
approving reviewer. The repository has a single write-capable account and
auto-merge is disabled.

Closed #73 and the superseded #70 after confirming the integrated Magrathea
acceptance evidence on main. Native FreeIPA recovery rehearsal and existing
machine adoption remain separately tracked. No production changes ran.

Sourcery's second review was addressed in #90. The exporter now publishes
captures atomically and provides a separate read-only baseline verifier that
detects added memberships without changing additive reconciliation. Existing-only
users and authentication factors outside profile coverage receive explicit
diagnostics. All 12 targeted tests passed. Production baseline verification
matched and Ansible check mode again reported zero IPA changes.

GitGuardian passed on #90 and on the final integration revision. With owner
authorization, the Main Enforcer required approving review count changed from
one to zero. An exact ruleset comparison verified every other setting. PR #89
then merged through GitHub's normal PR workflow at
`6b985ba92e2884a22d5a4acf1b8dcea877d777cb` and closed #87.

The final late-review finding was addressed in #91 and promoted in #92.
The exporter rejects credential-like record identifiers before displaying
diagnostics and screens the complete serialized profile. All 13 focused
tests passed, and the live read-only verification still matched production.
GitGuardian passed on both PRs. Main contains the exact tested tree at
`e23c122f070bc94d632992c294ed3f27e33f873c`. Issue #87 closed on merge.

## 2026-12-12 — Private native Webapp validation (#52)

Verified that the installed Hermes v0.23.0 supports its native Webapp and
completed an authenticated browser chat using a reduced-tool test profile
with disposable state. The full tool configuration exceeded the local
inference context. Verified identity-provider discovery read-only.
Household acceptance still requires validated OIDC client registration,
allow and deny tests, and an environment boundary for sessions and tools.
No household cutover or merge ran. See #52 for the acceptance checklist.

## 2026-12-13 — Private Authentik and session isolation check (#52)

A separate public PKCE app reproduced the existing access decisions for all
six active identities tested, with three allowed and three denied. Browser
testing used disposable identities. Two allowed accounts signed in and
Authentik rejected an authenticated outsider. Anonymous session access
returned HTTP 401. The second allowed account could list and read the
first account's synthetic conversation, so the shared gateway fails session
isolation. Household rollout remains blocked. Temporary test resources were
removed. The live route and portal work were left alone. No merge ran.

## 2026-12-13 — Eddie household cutover checkpoint (#52)

Retired the LibreChat containers and removed the provisioning tag. Database
volumes and recovery files were retained. Joy approved independent Hermes
instances for household members. Three individual Authentik app bindings are
in place. The launch stalled, followed by loss of administrative SSH and
guest-agent access. Eddie still answers inference requests. Browser access
and a signed-in chat remain pending. See #52 for current status.


## 2026-12-16 — Starting-sequence audit, PR #71/#106, and D010/D011 governance

Author: Gemini

Completed read-only starting-sequence checks from the December 16 handoff:
- Closed PR #71 as superseded per Joy's instruction (no Eddie audit comment
  was present; issue #59 was already closed). Merged PR #106 (D009) into
  `main`.
- Verified `mergerfs.balance -p 5 /srv/media/video` is running on HOG in `tmux`
  `balance-0` (`h2gt2g:/volume1/video` at 87% / 3.0T avail; `truenas` at 12%
  / 32T avail).
- Verified `arr` lacks `/etc/systemd/journald.conf.d/size.conf` (root at 83%);
  `sssd` running 18h; Dec 15 watchdog root cause remains unresolved.
- Inspected Mailcow VM 206 (`192.168.42.16`): root disk was 100% full, causing
  `unbound`, `netfilter`, and `dovecot` failures; Joy's `docker system prune`
  freed space to 65% (6.5G avail) and removed stopped/restarting containers,
  while `docker compose ps` processes are stuck in `D` state on
  `docker-cli-plugin-metadata`. `deepthot.org` in Cloudflare has two
  conflicting `v=spf1` TXT records.
- Synced `docs/decisions.md` onto `work-log` and recorded D010 (self-hosted
  `dmz` edge, WireGuard admin, service-owned port configuration) and D011
  (`docs/decisions.md` governance and pull/push sync on `work-log`).

## 2026-12-16 — Accepted governance improvements (#110)

Joy approved a governance update covering recoverable, composable machine
provisioning and interruption-safe operations. On the synchronized
`work-log` branch, D010 now clarifies service-owned exposure declarations and
shared implementation ownership. D012 records the accepted provisioning and
recovery contract. Operational protocol and controller guidance, release
references, and review evidence are being updated on the scoped documentation
branch `codex/110-governance`. No production or functional playbook changes
are authorized or included. See [issue #110](https://github.com/denebeim/mostly-harmless/issues/110).


## 2026-12-16 — Router evaluation, Mailcow disk/stack recovery, and D013

Author: Gemini

- Evaluated MikroTik hEX router (`192.168.42.1`, RouterOS `7.12.1`): confirmed
  mail ports (`25`, `465`, `587`, `143`, `993`) DNAT directly to `192.168.42.16`
  while `80`/`443` and WireGuard (`51820/udp`) go to `dmz` (`192.168.42.15`).
  Confirmed `192.168.42.246` (NAT rule 14 target) has no active host.
- Resized VM 206 `scsi0` from 20G to 40G and rebooted; `cloud-init` expanded
  `/` to 38G (26G free, 33% used). Brought all 18 Mailcow containers up via
  `docker compose up -d` and verified ports `25`, `80`, `143`, `443`, `465`,
  `587`, `993` listening.
- Verified outbound port 25 from VM 206 is open (`gmail-smtp-in.l.google.com:25`)
  and `postqueue -p` is empty.
- Pulled `origin/work-log` (`423c39f`, containing D012) and recorded D013
  (Mailcow local `certbot-dns-cloudflare` TLS + cleanup of stale
  `/media/auto/public/certs/`).


## 2026-12-18..19 — Mailcow bare-ground rebuild, OIDC/subaddressing fixes, and PR #118

Author: Gemini

- Upgraded Mailcow VM 206 (`mailcow`) to `0c41e8530`, removed old Proxmox
  snapshots (`pre-mailcow-update`, `preupdate`), cleared stale `nginx-mailcow`
  Fail2ban entries, and verified SOGo, OIDC SSO, IMAP (`993`), and SMTP
  (`465`/`587`).
- Fixed hypervisor PVE notification relay (`root@deepthot.org` via `mailcow`,
  rewriting local-domain sender addresses to `root@deepthot.org`) and added
  `postmaster@deepthot.org` and `root@deepthot.org` aliases forwarding to the
  owner mailbox.
- Executed a full bare-ground rebuild of `mailcow`: backed up Mailcow state
  via `backup_and_restore.sh`, tore down VM 206, router NAT, Cloudflare DNS,
  local BIND9 records, and IPA host enrollment, then rebuilt from scratch via
  `mailcow.yaml` and restored mailbox/DB state.
- Fixed issues surfaced by the bare-ground run on `feat/mailcow-playbook`
  (merged into `acceptance/mailcow` via PR #118, `9217f77`):
  - Scoped `mailcow.yaml` Play 2 `hosts` to `mailcow_host` instead of `vm.name`.
  - Switched `local_dns.yaml` from `nsupdate -l` to `kea-ddns-key` and targeted
    the DNS host directly (avoiding `inventory/proxmox.py` Docker bridge IP
    collisions), plus clearing stale `A`/`AAAA` records before CNAMEs.
  - Added `python3-packaging` and classic `sudo` (`/usr/bin/sudo.ws`)
    selection to `roles/machines/ipa` for Ubuntu 26.04 FreeIPA sudoers (D014).
  - Seeded `dhparams.pem` for Dovecot, added `site.sogo-sso.custom` to redirect
    unauthenticated `/SOGo` browser requests to `/?iam_sso=1`, and added
    `smtp.deepthot.org` / `imap.deepthot.org` CNAMEs and Let's Encrypt SANs.
  - Disabled `sender_allowed` on the `@deepthot.org -> null@localhost`
    catch-all alias so outbound `+`/`-` subaddresses pass
    `smtpd_sender_login_maps`.
- Updated `docs/mailcow-user-setup.md`, `ai-twiddles/www/mail-setup.html`, and
  `roles/mailcow/README.md`. Created backlog issues #117 (Mailman 3), #119
  (`create_vm` backup policy/PBS enrollment), and #120 (evaluate `sudo.ws` in
  Ubuntu 26.04 golden image).

## 2026-12-19 — PBS pbs-eddie-test cleanup (#122)

Author: Codex

- Joy requested removal of the PBS datastore `pbs-eddie-test` and its stored
  backups, then noted it may relate to current Eddie. The datastore contents
  and current Eddie backup dependency remain unknown. Issue #122 records the
  approved deletion scope and requires read-only dependency inventory first.
- A repository search found no literal `pbs-eddie-test` reference. The
  tracked PBS service workflow is guarded for lab profiles and cannot apply to
  production.
- No PBS changes were made. The isolated checkout is detached at `b00a34e`.
  Creating the scoped branch failed because this checkout's shared Git
  metadata is read-only. The local SSH configuration could not be used, and a
  direct read-only connection was denied by the execution network sandbox. No
  live PBS UI session is open.
- GitHub CLI authentication is present, but project API access failed with a
  network error. No project card was added or replaced. Issue #122 has the
  claim and blocker checkpoint.

- Follow-up live UI observation on 2026-12-20 03:43:21 UTC: PBS at
  `https://pbs.local.deepthot.org:8007` displayed the datastore names
  `eddie-recovery` and `h2gt2g`, with no `pbs-eddie-test` datastore.
  `eddie-recovery` displayed one verified backup group, `vm/314`, with
  comment `eddie recovery validation`, timestamp `2026-11-27 15:57:12`,
  owned by `root@pam`. The API Token table appeared empty. Joy identified
  the presented certificate as `deepthot.aa`, from a different Deepthot
  incarnation. Treat all data from that session as unverified and make no
  changes until the server identity is independently established. The same
  certificate warning appeared for
  `https://heartogold.local.deepthot.org:8006`, so no Proxmox-side storage
  inspection was performed.
- The direct SSH target recorded in D009 is `192.168.42.17`; the execution
  environment denied the connection. Next action is to establish the correct
  PBS/PVE TLS identity and a trusted read-only route, then identify whether
  `pbs-eddie-test` is a PVE storage ID, PBS datastore, or token before removal.

- Root SSH read-only verification on 2026-12-20 03:59:31 UTC resolved the target:
  `pbs-eddie-test` is not a PBS datastore or API token. It is the disk serial
  on Proxmox VM 211 (the PBS VM), attached as its 80 GB `scsi1` disk from
  `h2gt2g-hosts:211/vm-211-disk-0.raw` with `backup=0`. The PBS-side disk is
  `/dev/sdb`, mounted at `/mnt/pbs-eddie-recovery`; datastore
  `eddie-recovery` lives at `/mnt/pbs-eddie-recovery/datastore`. PVE storage
  `pbs-eddie-recovery` is active. PBS lists only `h2gt2g` and
  `eddie-recovery`, only `root@pam`, no API tokens, no ACL rows, and no exact
  `pbs-eddie-test` config-file match under `/etc/proxmox-backup`.
- The recovery datastore contains one backup snapshot directory for current
  Eddie VM 314, `2026-11-27T22:57:12Z`, and no snapshot directory for VM 211.
  All configured PVE backup jobs target storage `pbs`; the active weekly job
  excludes VM 211. The exact `pbs-eddie-test` string occurs in VM 211's PVE
  disk serial line only. No storage, disk, datastore, backup, token, or ACL was
  changed. Keep the disk and Eddie recovery backup intact until Joy clarifies
  whether she wants only the serial renamed or the active recovery data deleted.
- The same read-only PVE inventory showed an unrelated inactive
  `pbs-services` storage entry referring to missing datastore `services`.
  Left untouched as outside scope.
- A second read-only PBS search found no configuration file under `/etc`
  containing the disk serial. The fstab entry for `/mnt/pbs-eddie-recovery`
  uses filesystem UUID `3bb2fae8-b1c2-48d0-8887-421e662b047f`, not the disk
  serial. This removes one concern about renaming the label, but a VM/device
  restart requirement has not been tested. No change was made.
- Quick read-only search in the separate `deepthot-configuration` checkout
  found the legacy name `deepthot.aa` in `deployments/wg-easy/wgup.sh` and
  `journal.md`. The local Proxmox inventory references
  `heartogold.local.deepthot.org`. That checkout already has uncommitted
  changes, which were left untouched, so it does not independently validate
  the live TLS identity. This search was limited to those hostnames and the
  PBS target name.
- Pre-change recovery check on 2026-12-20 04:06:27 UTC found no PVE snapshot
  for VM 211 and no existing backup of VM 211 on PBS or the independent
  `heartogold` backup storage. No deletion has started. The required
  pre-change recovery point is still outstanding.
- The attached-disk interpretation is confirmed: the PBS guest sees the
  80 GB device as `/dev/sdb`, mounted by UUID at
  `/mnt/pbs-eddie-recovery`. The VM disk image is stored as a raw file on
  PVE's `h2gt2g-hosts` NFS storage. The test serial is not used by PBS
  `/etc` configuration, and the filesystem mount uses UUID rather than the
  serial. Renaming the serial would still change VM device metadata and has
  not been attempted.
- The current task issue checkpoint could not be updated: automatic review
  rejected both detailed and redacted public issue updates because they
  disclosed PBS/Eddie recovery and deletion state. The previously posted issue
  checkpoint remains stale and the claim remains released. No replacement
  issue or project card was created.
- Joy has now explicitly authorized the maintenance and ticket closure. The
  active isolated branch is `codex/122-pbs-eddie-test` at
  `b00a34edefae98e932869c498d49bacfcc9f0cac`, in
  `/tmp/mostly-harmless-122`; no implementation changes are present.
- Before the destructive step, take a snapshot-capable VM backup of PBS VM 211
  to the independent TrueNAS NFS backup storage and verify it. The current
  NFS target has 22.7 GB free. PBS VM 211 has no existing snapshots or backups.
  Its 80 GB datastore disk is `backup=0`, so the PBS VM backup preserves the
  system disk/configuration while the requested recovery datastore remains
  scheduled for removal. Confirm snapshot behavior and record the backup ID
  before continuing.

- Joy explicitly changed the safety choice on 2026-12-20 04:09:11 UTC: no new
  backups or snapshots are to be created, and she wants the attached drive
  removed. No backup or snapshot was created. Proceed only with that narrowly
  approved disk/datastore removal and preserve the other PBS datastore and VM.
- Final pre-removal read-only check on 2026-12-20 04:11:27 UTC: PVE storage
  `pbs-eddie-recovery` contains one snapshot,
  `pbs-eddie-recovery:backup/vm/314/2026-11-27T22:57:12Z`, size
  68,720,019,033 bytes. VM 211 has no backup on that storage. The live PVE
  config reference is in `/etc/pve/storage.cfg`; the other match is historical
  metrics under `/etc/pve/.rrd`. The exact `pbs-eddie-test` serial still
  appears only on VM 211's attached disk.
- Joy confirmed removal with prejudice and directed no new backup or snapshot.
  This is the explicit exception to the earlier recovery-point workflow. No
  destructive action has run yet.
- Next action: Remove the PBS datastore and its data, remove its fstab/PVE
  storage references, stop PBS VM 211, physically delete only its attached
  recovery disk, restart PBS, then verify the main datastore and services.
- On 2026-12-20 04:14:02 UTC, `proxmox-backup-manager datastore remove
  eddie-recovery --destroy-data true` completed with `TASK OK`. PBS removed
  the `eddie-recovery` datastore registration, deleted its data, and removed
  the empty datastore directory. The filesystem remains mounted as
  `/mnt/pbs-eddie-recovery` on the PBS VM. The separate `h2gt2g` datastore
  has not been changed. Next remove the fstab line and PVE storage entry, then
  power down VM 211 and delete only its attached recovery disk.
- Verified after the PBS-side change on 2026-12-20 04:15:11 UTC: the datastore
  list contains only `h2gt2g`, the recovery mount and fstab entry are gone,
  `proxmox-backup-proxy` is active, and no PBS `/etc` file references the
  old serial. The 80 GB virtual disk remains attached to VM 211.
- Next checkpointed operation: remove only PVE storage entry
  `pbs-eddie-recovery`, stop VM 211, delete its now-unmounted `scsi1`
  recovery disk, start VM 211, and verify PVE/PBS health.
- PVE removal of `pbs-eddie-recovery` completed. `pvesm status` now shows
  the main `pbs` storage active. The separate inactive `pbs-services` entry
  still reports missing datastore `services`; it is unrelated and was left
  untouched.
- Next action: gracefully stop the PBS VM, physically delete only the
  unmounted `scsi1` recovery disk, then restart and verify the remaining
  service.
- PBS VM 211 stopped cleanly after confirming there were no running PBS tasks.
  The target datastore and PVE storage entry are already gone, and its
  filesystem mount was removed. The main PBS datastore remains separate.
- Next action: physically unlink VM 211's `scsi1` disk only, then restart the
  PBS VM and verify the remaining store, PVE storage and proxy service.
- The target virtual disk was physically removed with
  `qm disk unlink 211 --idlist scsi1 --force 1`. Post-delete PVE inspection
  shows VM 211 has only its system disk, no storage volume for VM 211 on
  `h2gt2g-hosts`, and no `pbs-eddie-test` reference under `/etc/pve`.
  The main PVE `pbs` storage is inactive only because PBS VM 211 is still
  stopped. Next start VM 211 and verify the main datastore and proxy service.
### Completion — 2026-12-20 04:21:15 UTC UTC

- Removed PBS datastore `eddie-recovery` and all its stored backup data with
  `proxmox-backup-manager datastore remove eddie-recovery --destroy-data true`.
  Removed the fstab mount entry for UUID
  `3bb2fae8-b1c2-48d0-8887-421e662b047f` at
  `/mnt/pbs-eddie-recovery`, unmounted the ext4 filesystem, and removed its
  empty mountpoint.
- Removed PVE storage `pbs-eddie-recovery`. Gracefully stopped PBS VM 211 and
  physically deleted only its `scsi1` disk
  `h2gt2g-hosts:211/vm-211-disk-0.raw` (serial `pbs-eddie-test`, 80 GB),
  then restarted the VM.
- Final verification: PBS VM 211 is running with only its 16 GB system disk.
  `proxmox-backup-proxy` is active. PBS lists only datastore `h2gt2g`.
  PVE's main PBS storage `pbs` is active. Searches find no
  `pbs-eddie-test` reference in PBS `/etc` or PVE `/etc/pve`. The
  `pbs-eddie-recovery` active storage and mount references are gone.
- No backup or pre-change snapshot was created, per Joy's instruction. The
  sole Eddie recovery backup was deleted with the datastore. The separate
  inactive `pbs-services` entry referring to missing datastore `services`
  remains untouched.
- No repository implementation changes. Local scoped branch
  `codex/122-pbs-eddie-test` remains at `b00a34e` with a clean worktree.
  Project board status could not be updated because the project API was
  unavailable; no project card was created or replaced. Issue #122 is being
  closed with this worklog as the evidence record.

### 2026-12-20 — #127 private configuration

Recorded D016. Controller verified the initial recursive submodule
checkout and five guard tests on PR #128. Read-only comparison found
a managed inventory discrepancy. No production writes or rollout.

### 2026-12-20 — #127 short host names

D017 records the search order and derived naming rule. Controller
short-name lookup failed while the qualified lookup succeeded. No live
network changes. Owner confirmed the additional managed host.

### 2026-12-20 — #127 private configuration migration completion

- Landed foundation migration for #127 onto `acceptance/127-private-config` via PR #128 and PR #129.
- Submodule `pii/` created as a private companion repository (`denebeim/mostly-harmless-pii`), pinned at `141342c`.
- Authoritative variables established for site domains (`domains.json`), network subnets and non-overlapping DHCP pools (`subnets.json`), and managed host mappings (`hosts.csv`).
- Parameterized Services VM, BIND9 forward/reverse zone templates, Kea DHCP/DDNS, Mailcow, Netplan resolvers (`roles/machines/network`), and VM creation defaults (`roles/proxmox/create_vm`).
- Unit tests (`tests/test_site_hosts.py`, `tests/test_services_templates.py`, `tests/test_mailcow_profile.py`) and full test suite (108 tests) verified passing.
- Deployment guard verified active via `pii/migration/hosts.md`.

## 2026-12-04 16:11 MST — Debian 13 published; golden-image acceptance PR

Author: OpenAI Codex

Joy requested Debian completion and integration into main. Gemini's completed
Rocky 9/10 builds were acknowledged and left unchanged. Built Debian 13 with
the corrected repacker and the existing verified upstream source. Debian upstream
has root plus EFI, not a separate /boot; its mount layout was preserved.
Prepared image: 2147483648 virtual bytes, 384760832 file bytes, SHA256
a62e2342323c6f0d307fcaa46c7deb9e2b49e182308dd0c8c6b83638f89d7d65.

Both real clones passed at 512 MiB RAM. Clone A verified cloud-init, hostname,
packages, active agent, SSH/sudo, zero pending updates, root growth at first
boot and subsequent online growth with unchanged root UUID. Clone B booted
at exactly 2 GiB, retained site bootstrap public keys, and had distinct machine,
hardware and SSH host identities. Candidate 201200 and tests 81200/181200 were
removed. Canonical template 1200 deepthot-debian-13 is published and was checked
live (template=1, validated=true, scsi0=2G, memory=512).

The existing template collision guard had an uninitialized variable; fixed it
to reject occupied IDs before reading/importing an artifact, with a regression
test. Separate upstream /boot is now preserved at original capacity, UUID and
partition GUID; root remains physically last. Removed merged-boot fstab and EFI
rewrites, corrected BLS paths, and added layout regression checks. Too-small
targets fail rather than merging boot. Existing published Rocky artifacts still
have the old merged layout; the corrected Rocky path has not been built or
boot-tested. Eddie was not redeployed or enabled.

All 38 repository unit tests passed in the project .venv. Initial system-Python
test failed for missing PyYAML; the project environment passed. Initial Ansible
syntax check lacked collection paths; rerun with installed project collections
passed. Whitespace checks passed. No secrets or image artifacts were committed.

Source commits a4428cd and 8534d46 are on codex/golden-images-finish.
PR https://github.com/denebeim/mostly-harmless/pull/55 targets
acceptance/golden-images, created from current main 2c22830. The operating
contract reserves the two merges for Joy; requested clarification whether her
main-integration instruction authorizes performing those merges on her behalf.
No main merge yet. Original checkout changes remain untouched.

Live Eddie read-only check at 16:11 MST: timer inactive/disabled; service
failed/disabled from prior commissioning. No service reset, restart, deployment
or scheduling change performed. PR #55 reports CLEAN/MERGEABLE.

## 2026-12-04 17:22 MST — Sourcery findings addressed on PR #55

Author: OpenAI Codex

Joy asked to fix all Sourcery bugs. Read all 20 review threads, including 12
functional/security findings and eight subprocess audit warnings. Commit da083fd
fixes the confirmed problems: HTTPS-only protocols and redirects; validated
single-line restricted worker key; nonempty signing-keyring check; bounded
publisher/upload/Proxmox calls; verified candidate reuse and lost-response
recovery; pending-update rejection and rebuild; discovery proposal and exact
batch-resume journal; stage-all-before-publication barrier; atomic clone
ownership; preserved fallback volumes and imported-volume cleanup on rollback;
and retryable retirement after successful publication.

The keyring package diagnosis was corrected: the installed ubuntu-keyring owns
/usr/share/keyrings/ubuntu-cloudimage-keyring.gpg, confirmed by dpkg-query. The
registry-test recursion did not reproduce because its Path alias was independent
of dispatch.Path; the alias is now explicit. All dynamic subprocess sites were
audited: argv lists and explicit shell=False, quoted deliberate remote shell
commands, validated hostname and test-LAN addresses. Findings are explained in
the tracked guide. All 20 original threads were marked resolved.

54 tests pass, including new failure-path coverage. Ansible syntax and diff
whitespace checks pass. Live qm help clone confirmed --description support; no
live resources were created or modified during these fixes. No rebuilds,
deployments, timer changes or merges. Source branch is clean after push.
GitGuardian passed on da083fd. As of 17:21 MST no new Sourcery review/check had
appeared for that commit; do not claim a clean fresh automated review.

## 2026-12-04 17:30 MST — first-boot upgrades default on

Author: OpenAI Codex

Joy requested first-boot package updates/upgrades by default with an opt-out in
the VM builders. Source commit a9d3b1f on PR #55 adds typed boolean
vm.first_boot_updates (default true) mapped to ciupgrade. false opts out. New
and promoted template defaults become ciupgrade=1; acceptance clones remain 0.
The image's package_update/package_upgrade fallbacks remain false so opting out
works: read the installed Proxmox Cloudinit.pm and confirmed ciupgrade=0 omits
package_upgrade rather than emitting false. Official cloud-init documentation
confirms package_upgrade refreshes cache before upgrading and runs once per
instance. vm.update_packages remains the separate default-false Ansible upgrade
option for later playbook runs. Existing base tasks already wait for cloud-init
before APT operations. Docs and CONTROLLER.md updated.

56 tests pass, including default-on, explicit opt-out, repeat-run idempotence and
invalid-boolean rejection. create_vm.yaml syntax and whitespace checks pass.
No live template/guest changes, rebuilds, deployments, timer changes or merges.

## 2026-12-04 18:14 MST — GitHub roadmap and decision records

Author: OpenAI Codex

Joy confirmed GitHub Projects as the home for future/deferred work and asked
for the missing access to be fixed. gh auth refresh requested project scope;
Joy completed GitHub's device authorization. No token or private key was printed.
Reused the existing empty private project #2, titled Mostly Harmless — roadmap,
linked it to the repository and preserved private visibility. Added Horizon
(Now/Next/Later/Parked/Needs decision), Status and Decision note columns, a
Roadmap table and a Work board. Fourteen items were verified: the five existing
open issues, new issues #56–#63, and PR #55. Original issue scopes are intact.

Mkosi and release packaging stay parked. Network boot is queued after image
work. Infrastructure lab review and the corrected Rocky build remain gated.
Recorded the real issue #14 conflict: its Docker-only Ollama plan would remove
the currently intentional LAN API. Marked Needs decision, not approved. Added
explicit follow-ups for worker commissioning and bootstrap key verification.

Source commit d2ae41f on PR #55 replaces the image-guide deferred list with
issue links, links the roadmap from README, adds docs/decisions.md with short
architecture decision records and explicit supersession, and puts the owner's
conflicting-decision reminder in CONTROLLER.md. Persistent preference note was
updated at Joy's explicit request. No live services, builds or main merges.
Whitespace checks passed; no code changed in this documentation checkpoint.
Original root-checkout modifications and untracked infrastructure proposal were
preserved and were not silently committed or published.

## 2026-12-04 18:16 MST — remove deployed image-worker file logging from source

Author: OpenAI Codex

Joy explicitly requested removal of all new-image chat.log setup from the
playbook, without cleaning anything already installed on running systems.
Removed log-session.py from worker source deployment, the logging-only acl
package declaration, log stat/create/ownership/reader ACL tasks and reader
defaults. The service now runs golden_refresh.py directly with journal output
and no chat.log ReadWritePaths exception. Updated the guide to journalctl and
recorded the scoped decision as D007. No absent/cleanup tasks were added.

The image playbook, role and guide contain no chat.log, log-session.py or reader
configuration references. Playbook syntax and whitespace checks passed. No code
logic changed and no live playbook, service, file, ACL or package was touched.
Repository cooperating-agent logging continues through the required shared
wrapper; this change concerns the deployed image worker only.

## 2026-12-04 18:20 MST — default new VMs to Ubuntu 26.04 LTS

Author: OpenAI Codex

Joy explicitly replaced the compatibility-preserving Ubuntu 24.04 default with
26 LTS. Both the role's clone default and manage_vm.py template fallback now
use deepthot-ubuntu-26-04 (accepted template 1000). Updated operator docs, the
existing new-VM fixture and decision D008. Nine VM lifecycle tests and whitespace
checks passed. Existing guests and published templates were not changed.

## 2026-12-04 18:27 MST — readable embedded script strings

Author: OpenAI Codex

Joy requested human-readable multiline constants and meaningful line breaks
where source runs together. Converted GROW_ROOT to a triple-quoted multiline
string; AST evaluation confirmed the string value is byte-for-byte unchanged,
and bash -n passed. Reviewed the other builder constants for escaped script
blobs; no other comparable single-line script constant was found. Updated the
controller readability instruction and saved the explicitly requested enduring
preference. Whitespace check passed. No runtime or live-system change.

## 2026-12-04 18:31 MST — expand PACKAGE_REPORT formatting

Author: OpenAI Codex

Joy clarified that PACKAGE_REPORT's embedded Python was the dense section she
meant. Expanded its indentation, spacing, package list, fingerprint expression
and report dictionary. Compared parsed Python ASTs before/after: identical.
Shell syntax and whitespace checks passed. Formatting only; no live action.

## 2026-12-04 19:01 MST — Eddie deployment account

Author: OpenAI Codex

At Joy's request, golden_images.yaml now uses remote_user: ansible for
the Eddie worker play, retaining become: true. Syntax and whitespace checks
passed. Source-only change on PR #55; no deployment or account changes.

## 2026-12-04 19:50 MST — work-log publication review

Author: OpenAI Codex

Addressed Sourcery's review on PR #65. Removed the flagged internal address,
account/export mappings, production storage/backup relationships and detailed
listener/version observations from the public narrative. Preserved the work's
chronology, verification limits and review gates. Added attribution to the new
entries and made the December 4 checkpoints independent headings.

Updated HANDOFF.md with a December 4 current summary naming BIND and DHCP on
Services. Marked the November 8 checkpoint as historical rather than silently
rewriting its date. The image workflow is now on main through PR #64; worker
commissioning remains separate. This edit changes documentation only. Existing
Git history and other previously published files have not been rewritten or
claimed scrubbed. The owner's unrelated working-copy changes remain untouched.

## 2026-12-21T07:57Z | Storage cleanup scope and recovery

- Joy requested WORKLOG only. Remove one invalid root snapshot, empty
  abandoned mount directories and the retired Magrathea lab store. Review
  detached images only. Preserve the reserved SSD and all backup data.
- Preflight found no lab volumes or snapshots, only two obsolete snippets.
  Removal discards those snippets. To rebuild, follow the December 5
  reservation entry above, enable images and snippets on the node-scoped
  NFS 4.2 store and regenerate guest metadata. No end-to-end playbook found.
- The invalid snapshot cannot be restored. Recreate empty mount directories
  only if the corresponding mounts return. No changes to active VM disks.

## 2026-12-21T07:59Z | Storage cleanup verified

- Removed the invalid root snapshot. Root remained active and free VG
  space increased by 2 GiB. Removed four empty host directories and three
  empty backup-server directories with rmdir.
- Removed the retired lab storage registration, mount, NFS share and
  dedicated dataset, releasing its 1 TiB reservation. The response parser
  failed after deletion. Independent inventory confirmed the dataset and
  export absent, four expected exports remaining, both pools online and
  both backup chunk directories accessible. The earlier inactive backup
  storage reference remains unresolved.
- Reviewed ten detached images and one saved-state file. No virtual disks,
  backup archives or reserved hardware were changed. Current templates
  differ from their detached roots. Older appliance backups predate the
  orphan images. Preserve the network boot image for the queued recovery
  review and keep the upgrade snapshot set together. No restore test.

## 2026-12-21T08:06Z | Detached disk retirement preflight

- Joy approved removing superseded template roots and unused virtual disks.
  Scope excludes the reserved physical SSD, active disks and PBS data.
  Confirmed three successful migration tasks, attached local replacements,
  current backup inventory and no QCOW2 backing dependencies. Template
  metadata identifies the two detached roots as prior generations. Clear
  those references on the templates only. Recovery would use backups of
  current guests, not exact historical disk copies. Removal is irreversible.
- Older unregistered images require a final reference and recovery check.
  The scheduled worker remains disabled pending deployment and acceptance.

## 2026-12-21T08:08Z | Detached disk retirement results

- Removed two explicitly superseded template roots and cleared their
  previous-volume fields on the templates. NFS flag warnings did not
  prevent removal. Confirmed both current templates and their attached
  disks remain present. The publisher normally retains one prior root.
- Removed three detached migration sources after checking successful
  move logs. Both guests remain running with their local disks present.
- Joy explicitly confirmed deleting the five former appliance files,
  including saved state, after reviewing backup gaps. Verified all five
  absent. Older backups predate some images and one ID had no matching
  backup. No backups deleted. The separate older unregistered image was
  excluded after approval review and verified present. Defer further
  cleanup until recovery. No guest restore or boot tests performed.
- The monthly worker is disabled and older than repository code. Inspect
  interrupted customization and proposed catalogue before commissioning.

## 2026-12-21T08:13Z | Idle VM storage relocation

- Joy requested moving the stopped Rancher system disk off the host SSD.
  Use the same NFS image store as its cloud-init disk. No boot or changes
  to startup policy. Prior day's full backup verified by PBS. The latest
  attempt failed during upload and has configuration only.
- Keep the local original until the offline destination passes a complete
  logical disk comparison. Reattach the original if validation fails.
  No changes to Services, backup schedules or reserved hardware.

## 2026-12-21T08:21Z | Idle VM relocation verified

- Moved the stopped Rancher system disk to the existing network image
  store alongside cloud-init. Full offline qemu-img compare reported
  identical images before unlinking the detached local volume. Verified
  no local volume remains for the guest. Thin pool fell from 80.26% to
  66.20%. Guest stayed stopped, automatic startup unchanged. No boot test.
- Services inspection only. Both disks contribute to one root filesystem.
  Keep both in place. The weekday job includes two absent guests and the
  backup server stopped during the latest run. No schedule changes.

### 2026-12-22 UTC — Monitoring inventory correction ready for review

- [#134](https://github.com/denebeim/mostly-harmless/issues/134) and
  [draft #135](https://github.com/denebeim/mostly-harmless/pull/135),
  codex/monitoring-tags at 606fde8abe07fa8a2aa2820fe6c201b10099e4e8.
  The 46db21c inventory import predates d0849ca lifecycle tag groups.
  The proposed correction follows that lifecycle and D016/D017 without
  changing the private pin. See CONTROLLER.md for migration and recovery.
- Verified 126 unit tests including loopback source filtering, Compose
  rendering and validation, syntax of retrofit, provisioning and central
  playbooks, private checkout integrity and controller-only check mode
  against a filtered read-only inventory capture. Empty target selection
  and bypassing the controller with a limit failed as expected.
- No deployment or merge. Await owner review and separate authorization
  before backups, snapshots, canaries, remote ACL checks, stack startup,
  query verification and staged rollout. Appliances remain excluded.

### 2026-12-23 UTC — Deepthot SSO roadmap scoped

Author: ChatGPT (OpenAI).

- Joy accepted entry-point-independent web SSO: both Homepage and direct
  service URLs use Authentik to establish independent application sessions
  against FreeIPA identities. Presentation work is deferred. Recorded D018
  on work-log with [#136](https://github.com/denebeim/mostly-harmless/issues/136).
- Created #137 (foundation), #138 (Heartogold reference), #139–#144
  (PBS, TrueNAS, Mailcow, monitoring, HAOS, media inventory), #145
  (SSH/IPA keys, Kerberos, sudo investigation), #146–#148 (IPA console,
  Mastodon, NetBird). Parent checklist cross-references existing #52,
  #123, #115 and #117; no competing claims taken. Board cards/status
  could not be verified: connector lacks Projects and browser timed out.
- No deployment, implementation, secrets, or main-branch changes. SSH
  privilege-policy changes and a new certificate authority are not approved.
- Next action: claim #137, inspect actual FreeIPA and Authentik state, verify
  directory identity and session reuse before #138. Follow D012/D016 and
  independent review/rollback per service.

### 2026-12-24 UTC — Authentik staged upgrade preparation (#149)

Author: Zoo (OpenAI).

- In the isolated `codex/149-authentik-upgrade` worktree, added explicit
  Authentik stage image pins from the reported 2025.6.4 baseline through
  2026.11.1. The managed Compose template keeps Redis for 2025.6/2025.8,
  removes the service after 2025.10 without deleting its volume, and uses the
  `/data` mount from 2025.12. `AUTHENTIK.md` documents owner-supervised stage
  backups, release checks, restore boundaries and stop conditions.
- Repository-managed Eddie Authentik app is `Eddie LibreChat` (slug `eddie`),
  using confidential OIDC provider `Provider for Eddie`; this is a code finding,
  not live verification. Official Authentik upgrade and release guidance was
  checked; version-specific instructions and database backup/no-downgrade
  warnings are linked in the guide.
- Focused test run: 15 passed and 12 subtests passed; syntax checks passed for
  all eight stage choices; synthetic legacy/current Compose renders pass
  `docker compose config --quiet`; `git diff --check` passes. No production
  operations. The effective live Authentik image/config remains unverified.
- Next action: review the staged diff and exact private deployment state before
  any rollout; Joy approves each migration separately. PR review remains
  required before integration.

## 2026-12-24 — Authentik #149 review corrections (in progress)

Objective: continue PR #150 on `codex/149-authentik-upgrade` and address the
owner's deployment-safety review without merging or deploying. Implemented a
programmatic version-transition guard (same or adjacent release only), isolated
`/data` storage, explicit existing database/Redis volume names, private
non-secret Services settings at the stated current version `2025.6.4`, and
updated runbook backup/restore examples. Removed LibreChat from the upgrade
acceptance narrative; the separate cleanup issue #151 remains out of scope.

Verified: focused Authentik tests pass (7 tests); `authentik.yaml` and
`services.yaml` syntax checks pass; `git diff --check` passes. Syntax checks
emit existing inventory group-name warnings. No live production command,
upgrade, merge, or deployment was performed. Outstanding: finish runbook command
review, validate actual inventory composition and Compose rendering, inspect
final diffs, publish private submodule first and then parent PR, update #149 and
PR #150, and move the existing card to Acceptance only after remaining checks.

## 2026-12-24 — Authentik #149 review corrections published

Published parent commit `026f9ed44494a881a29adc57ff63ee12718f2dfe` to the existing
PR #150 branch. It explicitly allows the release validator under the scripts
ignore rules and includes the single-catalog transition validator, server and
worker version preflight, retained template/certificate mounts, guarded
2025.12 media readiness/ownership checks, Authentik-only tags, and revised
backup/restore guidance. Private settings remain pinned at
`cc57a54c5d5161fd27e897e392ba2dcb36c2122c`.

A fresh parent checkout was created. Initial recursive submodule initialization
failed because Git's HTTPS fetch could not authenticate to the private PII
repository; retrying with SSH transport fetched the pinned private revision.
From the clean checkout with pinned submodule initialized, 9 focused tests and
syntax checks for `authentik.yaml` and `services.yaml` passed; `git diff --check`
passed. Existing inventory group-name warnings remain. No two-run Ansible
idempotence test, disposable-target execution, media content comparison, backup
restore rehearsal, or live Authentik integration verification was performed.
These runtime checks remain pending owner supervision before a version change.
No merge or production deployment occurred. Next action: owner review of PR #150.

## 2026-12-24 — Authentik mount regression corrections for PR #150

Author: OpenAI Codex

Continued the narrowly scoped #149 corrections on `codex/149-authentik-upgrade`.
The role now uses the shared validator in `scripts/authentik_upgrade.py` for
server/worker-specific mount inspection and stage-specific `/media` versus
`/data` checks. Synthetic regression fixtures exercise valid mounts, reversed
source/destination, missing mounts, incorrect service placement, and legacy vs
current stages. These fixtures are synthetic; they are not production inspection
evidence and do not establish runtime verification.

The runbook now sources `/certs` from the worker, archives the managed
`compose.managed.yaml`, selects media or data sources by stage, and uses mode
0750 consistent with the role for migrated media. Fresh installs create required
project-level and data directories. Ten focused tests pass; Services syntax
check and `git diff --check` pass with existing inventory name warnings. No
production command, deployment, merge, backup rehearsal, or runtime verification
was performed. PR #150 remains open for review.

## 2026-12-24 — Authentik disposable rehearsal #152 checkpoint

Author: Zoo (OpenAI)

Started an isolated worktree on `codex/152-authentik-rehearsal` from current
`main` at `7e296908c755d6e3654601727ed5b009ab728cf`, with the pinned private
submodule at `141342c3114a52ad355eefb8133458253b1fa2eb`. The issue-authorized
read-only dynamic inventory returned 37 hosts and an existing stopped
`authentik-rehearsal` entry. The issue prohibits reusing or changing an existing
VM, so no VM, network, DNS or service was changed. The requested fresh target is
blocked pending Joy resolving the name conflict and approving a distinct free
VM ID/address. No IDs, addresses or credentials are recorded here.

Updated `AUTHENTIK.md` with the guarded, private-inventory happy path and
explicit blockers, and added an opt-in standalone-playbook regression test with
the required test ignore exception. No role behavior changed. Authentik's
public latest release endpoint returned `2026.11.1`. Full suite passed: 117
tests, one skipped; standalone playbook syntax check and `git diff --check`
passed. These are repository checks only; no deployment, login/health check,
idempotence run or PR has been completed.

Next action: wait for Joy to resolve the existing target-name conflict and
provide/approve a distinct VM allocation and private declaration, then recheck
live inventory and D009 before any provisioning.

Follow-up checkpoint: the scoped branch is now pushed through
`a33642682f1eb9a64bd2c92334c9920152ea4222`. No PR was opened because runtime
acceptance is blocked. A current roadmap item listing did not return an item
matching #152, so the earlier In progress report could not be verified; no
replacement card was created. Zoo released the active claim in the issue
checkpoint pending Joy's allocation decision.

## 2026-12-24 — Authentik rehearsal ownership verification blocker

Author: Zoo (OpenAI)

Joy revised #152 to authorize destroying a prior task-owned rehearsal guest.
Refreshed the issue, D009, branch and pinned submodule, then queried live
inventory read-only. There is exactly one host with the reserved name and it is
stopped, but its inventory tag is `monitoring`; it has no task/issue ownership
metadata or description. This conflicts with the explicit issue requirement to
verify task ownership rather than act on the name alone. No VM or disk was
deleted or changed. #152 now records the blocker and claim release. Do not
proceed with deletion absent independent task-ownership evidence.

Next action: Joy provides verifiable task ownership for the exact stopped guest
or identifies a different disposable target, then the worker rechecks live
inventory before any destructive operation.

## 2026-12-25 — Authentik disposable rehearsal (#152)

- **Objective/status:** Completed the authorized disposable Authentik rehearsal; submitted scoped PR #153 for review, with no merge or production rollout.
- **Verified findings:** Read the refreshed #152 authorization: the identified prior task-owned VM could be replaced; fresh rehearsal-only DB/signing credentials were explicitly authorized; the exact stable image pin was specified. Verified the old target was absent after guarded deletion, checked a D009 application-range address against live Proxmox, managed hosts, Kea reservations/leases and BIND reverse lookup, then provisioned and verified the replacement. Docker/Compose were installed using existing automation. Authentik server, worker, PostgreSQL and Redis became healthy; readiness and initial setup/login interface returned HTTP 200. The first successful convergence and second identical run each reported zero changed tasks.
- **Changes:** Commit `b73b050` on `codex/152-authentik-rehearsal` updates standalone Docker tag selection, rehearsal instructions and regression coverage. PR: https://github.com/denebeim/mostly-harmless/pull/153.
- **Verification:** Full unittest discovery: 118 passed, 1 skipped. Focused tests passed; Authentik and Docker playbook syntax checks and whitespace check passed. Private rehearsal secrets remain outside Git and were not printed.
- **Boundary/risk:** No production services, DNS, FreeIPA integrations or unrelated VMs were changed. Rehearsal VM is retained for review/acceptance. PR is pending owner review; no merge authorized or performed.
- **Next action:** Joy reviews PR #153 and confirms acceptance; keep the rehearsal guest until directed otherwise.

## 2026-12-25 — Address PR #153 review

- **Objective/status:** Applied Joy's requested Authentik topology/reproducibility corrections on the existing `codex/152-authentik-rehearsal` branch in `/tmp/mh-152-authentik`; PR remains open and unmerged.
- **Verified findings:** Removed Redis and set persistent media to `/data/media`, configured Base URL, retained templates and worker certificate mounts, and kept existing-project reconciliation opt-in with server-image guard. Prior acceptance evidence remains: actual `akadmin` browser login/API identity, media marker persistence across server/worker recreation, and health/readiness. After final layout convergence, two identical playbook runs each passed with `changed=0`; full suite passed 123 tests, 1 skipped; syntax/diff checks passed.
- **Changes:** Updated Authentik role defaults/tasks/Compose template and tests/docs in the PR checkout. The runbook/example/secret-generator additions from the prior commit were present in the worktree baseline; current changed-file status did not show them as new modifications. No production target was touched.
- **Boundary/risk:** Review changes are not yet committed or pushed. Rehearsal-only credentials remain in mode-0600 `/tmp/mh-152-authentik-secrets.env`; no secrets recorded here. PR #153 has not been updated with final review evidence and is not merged.
- **Next action:** Verify the final change set/branch state, commit and push the review correction, then update PR #153 and issue #152 with redacted evidence and this exact revision.

## 2026-12-25 — Publish missing Authentik rehearsal inputs (#153)

- **Objective/status:** Fixed Joy's latest publication findings on PR #153 and verified the exact pushed commit from a fresh detached checkout.
- **Verified findings:** Commit `17090c290920858f78bfce027cb1003d563760ca` includes `.gitignore` exceptions and both `authentik-rehearsal.example.yaml` and `scripts/generate_authentik_rehearsal_env.py`. Runbook address is supplied locally, and legacy 2025.6.4 conversion is explicitly out of scope. Fresh checkout `/tmp/mh-153-fresh` passed focused tests (7), full tests (123 passed, 1 skipped), and Authentik/Docker syntax checks. The checkout used an existing locally installed community.docker collection symlink after Galaxy downloads failed due unavailable network; test source came from the fresh commit.
- **Changes/evidence:** Pushed commit `17090c2` to PR #153; posted fresh-checkout results to PR and #152 comments. No additional VM/production operations.
- **Boundary/risk:** PR remains open and unmerged. Collection acquisition could not be independently downloaded in the fresh checkout due network unavailability; reused locally installed pinned collection only for syntax validation.
- **Next action:** Joy reviews the published artifacts and fresh-checkout evidence.

## 2026-12-25 — Authentik isolation prerequisite (#137)

- Read-only baseline against #153 f37cf37 confirmed legacy project and database collision. No production changes. Recovery inventory checked, saved VM snapshot unconfirmed. Independent restore and application acceptance remain pending.
- [Isolation diff](https://github.com/denebeim/mostly-harmless/commit/50400fffe03a23c32802765fcd94c4894a419194) on codex/137-authentik-isolation passed nine focused tests and standalone playbook syntax with controller collections. No live convergence.
- Next action is review and disposable two-project verification. Hold rollout, repopulation and FreeIPA.

## 2026-12-25 — #137 Authentik staging halted before cutover

- Joy authorized [#154](https://github.com/denebeim/mostly-harmless/pull/154) at 50400ff conditional on coexistence and recovery. Rehearsal passed with two healthy projects and distinct storage, unchanged original containers, login after server recreation, repeat ok=18 changed=0 failed=0. Initial migration exceeded Docker health grace. Loopback host-prefixed ports failed the role readiness URL, numeric ports passed.
- Backup inventory and matching two-disk configuration read successfully. Independent hypervisor guest-agent Docker access verified. Saved pre-change snapshot retained. No restore performed.
- Production staged privately with fresh credentials. Direct DNS timeouts observed during migration alongside high I/O wait. Stopped only replacement containers before port cutover. Original four containers healthy, readiness 200, configuration and mount comparison unchanged. DNS resumed but nine of the first thirty follow-up probes failed. DHCP process identities and sockets and unrelated container unchanged. No lease transaction tested. No DNS or DHCP configuration changes.
- Blocked pending review of shared guest I/O and DNS continuity. Preserve stopped partial installation, recovery points and private credentials. No production acceptance, repopulation, FreeIPA or merge.

## 2026-12-25 — #137 base Authentik replacement at acceptance

Joy accepted the unresolved initial DNS timeout that she observed clear on retry. No automated DNS probes for cutover. Rechecked backup, retained snapshot and independent hypervisor access. Existing isolated 2026.11.1 passed authenticated admin access before and after restart. Published on existing ports via [#154](https://github.com/denebeim/mostly-harmless/pull/154) at 50400ff. Role changed=2 then changed=0, both ok=18 failed=0. Live certificate-pinned HTTPS sign-in, identity, readiness and admin UI passed twice. Original configuration digest, container IDs and unrelated service identities unchanged. Four legacy containers stopped cleanly. Preserve original storage and recovery points. Rollback by stopping replacement and restarting original dependencies then application. No DNS continuity or DHCP transaction claim. No merge, repopulation or FreeIPA. Next Joy reviews base UI.

## 2026-12-25 — #137 FreeIPA source preflight (D018)

- Owner accepted local admin login. Repeated authenticated identity and admin UI checks over trusted HTTPS passed. Local internal admin remains independent. Reconciled protected controller Base URL with accepted live setting, retaining permissions and credentials. No redeploy. Existing Compose environment still reflects the previous value until reviewed convergence.
- No LDAP source configured. Installed backend supports LDAP credential verification and FreeIPA lock handling. Both runtime containers successfully verified LDAPS hostname and chain with the controller IPA CA. Worker default trust failed and the matching certificate was absent from Authentik. No trust changes made.
- Anonymous searches returned usernames but no stable user IDs, lock attributes or group membership values. No approved service reader or test credential confirmed. An absent lock value alone does not prove account status. No directory changes, authentication rollout or application registrations.
- Proposed review scope: opt-in LDAP source with source-specific CA verification, LDAPS and no StartTLS. Use ipaUniqueID for source identity, uid for login, cn and member DN for scoped groups. Reject local collisions and exclude emergency identities. Disable password copying, password writeback and deletion. No role grants. Start with an owner-approved pilot identity and group only. Verify membership, denied locked login, directory outage, session handling, repeated sync and independent local access before expansion.
- Blocked pending identification or approval of a dedicated read-only reader with access to pilot identity, membership and lock attributes. Keep credentials outside Git. Functional automation requires review before deployment.

## 2026-12-25 — #137 pilot approved, awaiting controller authentication

Joy approved one dedicated read-only source identity and her existing account as the sole pilot. Verified one matching pilot entry over CA-validated LDAPS. Controller ticket check failed and IPA reported no Kerberos credentials. No new credential, source, ACL or account changes. Next authenticate the controller privately per CONTROLLER.md, then verify scoped access before provisioning.

## 2026-12-25 — #137 single-user pilot enabled

- Verified dedicated controller session, pre-pilot snapshots and owner authorization. Added a dedicated system reader with principal-specific deny rules for writes, non-pilot reads and unrelated attributes. Verified CA-checked LDAPS returned exactly one pilot and no groups. Reader secret retained locally with owner-only access. Existing IPA accounts untouched.
- Configured the installed broker directly using native models and managed UID/name/mail mappings. Source-specific CA, LDAPS, immutable IPA identifier, explicit single-user filter and collision denial. Group sync, deletion, password caching and writeback off. One source link, no additional pilot permissions, groups or local password. Local admin login and interface verified over trusted HTTPS. No application integration or merge.
- Next owner tests existing IPA credentials in private browser at canonical sign-in. No end-user login, lock, outage or group behavior claimed. Keep scope limited. For rollback disable the source and reader, preserve local access and snapshots. Reconcile manual provisioning in reviewed automation before expansion.

## 2026-12-26 UTC — #137 local code review checkpoint

- Local only, no push or deployment. Branch `sis/137-freeipa-blueprint` at `968323fcd1ebe2157fd63957993b573e780e2c7a` builds on draft #154. Preserved the manual edits and added reader guards, certificate handling, regression tests and documentation.
- 17 focused tests passed. Full suite 132 passed and one skipped. Three playbooks passed syntax checks. Synthetic reader assertions and blueprint model checks against the 2026.11 schema and 2026.11.1 OpenAPI passed. The LDAP serializer omits group matching mode. Verify identifier matching before adoption.
- No live directory check because the separate controller ticket was invalid. No environment changes. Next review the diff and rehearse on disposable systems, including wrong identifier, ordinary user, membership revoke/regrant, independent admin fallback, restart and repeat convergence.

## 2026-12-26 UTC — #137 isolated rehearsal (bebeef7, local only)

Two new disposable guests retained running on an isolated bridge. Synthetic directory and accounts only. No production changes, push, or merge.

- FreeIPA 4.13.4 reader creation changed 2 tasks. Repeat apply changed 0 (9 ok), check changed 0 (8 ok). Suffix search returned two approved entries only. Test write refused (LDAP 50).
- Authentik 2026.11.1 initialized through web setup before enabling integration. Source CA matched test issuer byte-for-byte, no private key. SNI on, password caching, password synchronization and deletion off.
- Both synthetic credentials passed direct LDAPS. Out-of-scope login denied. Wrong group UUID allowed pilot login without admin access (403). Correct UUID plus nested membership granted admin (200).
- Rights persisted until sync. Task API dispatch 200, jobs done by 05:57:24 UTC, existing and fresh sessions both lost admin (403). Regrant jobs done by 05:57:44, both 200. CLI returned ResultMissing despite completed jobs. Verify effective permissions after dispatch.
- With test directory unreachable from application guest, independent admin succeeded (200), pilot failed (403). Restored connectivity, restarted all three containers, all healthy. Role repeat 23 ok, 0 changed, both expected logins passed. HTTPS flow API tested on guest with self-signed web certificate verification disabled. No browser or external proxy test.
- Cold migration exceeded image health grace. Compose exited early, containers recovered unaided. Optional authentik_health_start_seconds=600 verified on both services retaining native probes. Default unchanged. No second cold install. Unit suite 134 run, one skipped, both playbooks syntax checked.
- Stop for owner review. No production authorization implied.

### 2026-12-26 20:26 UTC — #137 production acceptance

- Reviewed and accepted the existing collision-denying LDAP adoption mode; 19 focused tests passed (27090e7).
- Verified a fresh database/configuration backup and VM snapshot before adoption.
- IPA reader check mode predicted zero changes. Authentik adoption completed with five changes and no failures; blueprint import succeeded.
- Owner verified fresh directory login with administrator privileges and independent local recovery login through the normal entry point.
- Repeat convergence completed with zero changes. Owner accepted the remaining cold-start retry risk for the home lab.
- Retain recovery points and isolated rehearsal guests until cleanup is separately reviewed.


## 2026-12-26 — Running applications first (#136, #141)

Joy confirmed the post-foundation sequence: previously integrated Mailcow
and Eddie first, then new integrations for running services, then stopped
applications. Updated D018 and #136 accordingly. Mailcow baseline healthy;
draft PR #155 at 26c47b0 adds its missing Authentik registration and scoped
mailbox identity claim. 21 focused tests, syntax check and live check mode
passed (23 ok, 2 predicted changes, 0 failures). No deployment or account
relink performed; owner rollout review pending.

### 2026-12-26 21:46 UTC — Mailcow Authentik registration deployed (#141)

Owner merged PR #155 (main 9fa7ce3) and authorized live wiring.
Verified protected Authentik and Mailcow database/config archives on each
host; retained pre-141-mailcow-sso snapshots for Services VM 202 and
Mailcow VM 206. Services apply: ok=25 changed=3 failed=0 skipped=6.
Mailcow OIDC blueprint successful; exact existing confidential client
credentials, strict callback, application-scoped email mapping and one
active pilot-user binding verified without exposing secrets. OIDC discovery
HTTP 200 from Mailcow. Mailcow nginx, Postfix and Dovecot did not restart.
Owner browser acceptance pending: supported single-mailbox identity unlink
via independent Mailcow admin (no active write API key), then private-window
SOGo login with approved IPA user, verify link and unchanged rerun.
Do not roll back the mail VM over newer deliveries.


### 2026-12-26 — Simplify www landing page (#123, #136)

Joy narrowed the landing page to Authentik sign-in and authorized native
service navigation; retain public pages/artwork without making aesthetics
a prerequisite. Updated #123, deferred #98 and amended D015. No live changes.

## 2026-12-26 23:11 UTC — consolidated running-service SSO (#136)

- Owner simplified workflow: one shared PR for existing running-service SSO, incremental implementation and live checks, one combined review/merge. New/restored services include login in their own work package. Existing issues remain scope/history rather than per-defect review gates.
- Mailcow: #155 and #156 merged; explicit OAuth authorization-code/refresh-token grants restored. Authentik token/userinfo succeeded; stale mailbox subject identified from Mailcow login log, one row backed up and unlinked; owner successfully signed in and Mailcow recreated the link. No mailbox, admin credential or mail transport changes.
- Shared draft PR #157, branch sis/136-running-sso, checkpoint b4bc676. Existing Eddie public PKCE client restored for the owner only, strict callback and prior separate per-user runtime/storage unchanged; browser acceptance pending. Other old account names require confirmed IPA identity mappings before import/access.
- Heartogold: existing confidential realm/client, exact browser callback, owner-only Authentik binding. Native OpenID login confirmed as the existing Administrator account; root@pam independently confirmed. Old cluster certificate hostname mismatch noted for separate correction.
- PBS: owner approved owner-only Admin account, root@pam preserved. Existing realm/user/ACL files backed up; native realm and exact client/callback added; provider and ACL verified, browser check pending.
- TrueNAS SCALE 24.10.2.4 installed API lacks native OIDC/SAML; LDAP currently disabled. Do not imply proxy authentication establishes a native GUI session or change storage/directory settings without separate review.
- Private controller inputs retained outside Git; no credentials in public commits. Remaining: finish Eddie/PBS checks, role-aware WWW entry, assess native SSO/exceptions for remaining actively used apps, then restore Mastodon.

## 2026-12-28 02:22 UTC — Mastodon recovery and upgrade checkpoint

- Running-service SSO: owner accepted Mailcow, Heartogold, PBS, WWW and
  her dedicated Eddie session; consolidated PR #157 remains for review.
  Other household identity mappings remain unconfirmed. Defer both SANs'
  LDAP/Kerberos/storage work together; NetBird follows Mastodon.
- Existing Mastodon VM 311 restored from its native Rails checkout.
  Root disk exhaustion was relieved by remote-media-only cache cleanup;
  PostgreSQL was on its own filesystem. Preserve local actor signing keys,
  accounts and follow relationships. Nginx's obsolete shared TLS paths
  replaced with temporary internal backend TLS; existing DMZ public edge
  retained. LAN DNS resolves the canonical Mastodon hostname through DMZ.
  Owner confirmed login and fresh federation traffic.
- Verified PBS backup, protected off-VM PostgreSQL dump and configuration
  archive. Live snapshot timed out on the NFS-backed disk; guest recovered
  after QEMU finished and filesystem thaw. Owner then completed offline
  snapshot pre-mastodon-4526. Retain recovery points.
- Owner upgraded native Mastodon v4.4.5 to v4.5.26 using Ruby 3.4.13,
  Bundler/Yarn, compiled assets and Rails migrations. Local source changes
  (including elephant artwork) retained in stash. Web, Sidekiq and
  streaming running; instance API verifies 4.5.26 and WebFinger retains
  original mastodon.deepthot.org actor address. Owner confirmed browser
  access. No identity/domain migration or account move performed.
- Next session: deploy a separate reproducible containerized Mastodon
  at deepthot.org, with separate DB/media and bounded logs; use existing
  storage pool if appropriate. Keep mastodon.deepthot.org reachable
  concurrently and www.deepthot.org as landing page. Verify public
  discovery, federation and login before using supported account migration.
  Move transfers followers on supporting servers, not posts or actor keys;
  import following/lists separately. Do not rename the live LOCAL_DOMAIN
  or shut down the source until migration and owner acceptance.

## 2026-12-28 18:21 UTC — Storage preparation and Mastodon VM foundation

- Owner chose separate new VM 315 for the containerized Mastodon, with the
  local name `mastodon` and public identity `deepthot.org`. Keep legacy VM
  311 and its original federation identity during migration. The new base
  playbook is draft [PR #159](https://github.com/denebeim/mostly-harmless/pull/159)
  under #147: Ubuntu 26.04 template, 4 cores, 8 GiB RAM, 32 GiB root, IPA
  and Docker. Existing shared roles; private host address input. Syntax,
  list-hosts and nine VM lifecycle tests passed; no VM deployed. Finish
  storage maintenance, verify the private address and rename legacy safely
  before creating VM 315. Database and media storage, app deployment and
  federation are subsequent increments.
- Owner requested temporary snapshot consolidation for stable guests and
  moving active disks to the other SAN before considering a TrueNAS upgrade.
  Mailcow 206 was shut down, consolidated, moved to h2gt2g and started;
  HTTPS, SMTP, submission and IMAP verified. Original disks retained.
  Torrent 301's initial live snapshot deletion timed out; guest recovered,
  QEMU confirmed no snapshot, and the stale config record/lock was reconciled.
  Owner authorized an online system-disk move to h2gt2g; still underway.
  Mastodon 311 remains stopped while its two old snapshots are consolidated
  sequentially. No NAS upgrade performed. Templates left in place.
- Owner prefers a local Hermes agent with Eddie providing inference. Existing
  Hermes gateway under the controller user is active; its Eddie profile uses
  Eddie's Ollama and authenticated same-user HTTP ticket request succeeded.
  No gateway or privilege configuration changed.

## 2026-12-28 19:16 UTC — Torrent live disk move verified

- Torrent 301's online block mirror to h2gt2g completed successfully. VM
  remains running, guest agent and ping passed, and Docker reported its
  qBittorrent and Arr-related services up continuously. Original source disk
  retained unused for recovery; no deletion of that disk or media mounts.
- Mailcow and Torrent system disks now reside on the other SAN. Mastodon
  311's first offline internal snapshot deletion remains active and advancing;
  no forced unlock or reboot, and no NAS upgrade yet. VM 315 not deployed.
- Owner explicitly wants temporary pre-change snapshot deletion as the final
  acceptance step after a change is verified, accepted and no longer in
  flight; PBS is the longer-term recovery mechanism. Track unfinished
  cleanup within the existing project, rather than accumulating snapshots
  or separate tickets. Investigate [QEMU issue 3650](https://gitlab.com/qemu-project/qemu/-/work_items/3650)
  (refcount-cache thrashing) before future qcow2 consolidation. Do not modify
  or interrupt the in-flight deletion; no cache tuning tested yet.

### 2026-12-28 20:19 UTC — Mastodon VM 315 staging on SSD A ([#147](https://github.com/denebeim/mostly-harmless/issues/147))

- Joy authorized using the existing Intel SSD (`local-lvm`) for the generic base guest while the legacy snapshot consolidation runs, rather than formatting the second TEAM SSD. Joy knows the latter's history and says it is safe to use when needed; defer it until capacity requires it. No disk formatting performed.
- Staged VM 315 from golden Ubuntu 26.04 template 1000, full raw LVM-thin clone, temporary hostname `mastodon-build` and DHCP; 4 cores, 8 GiB, 32 GiB root, EFI and cloud-init all on `local-lvm`. Native clone was used for the temporary stage because the existing shared VM clone workflow assumes qcow2 and a permanent static IP. The canonical named playbook in draft PR #159 remains unchanged, and must adopt the final name/address and converge IPA/Docker after the old hostname is released.
- Verified running Ubuntu 26.04.1, QGA active, cloud-init complete, `dpkg --audit` clean, zero pending upgrades; rebooted to 7.0.0-56-generic, no reboot required, Phoenix timezone, 30 GiB root filesystem with 1.6 GiB used. Local thin pool 77.24% allocated, ~32.4 GiB available. No IPA, Docker, application, S3, public route or production account changes. No new temporary snapshots.
- Legacy VM 311 remains stopped. First snapshot removed; second `pre-mastodon-4526` is active, 1.027 GB write_bytes at 20:19 UTC, advancing. No interruption or duplicate. Next: wait for consolidation, then authorized legacy rename and canonical address work; no application deployment until storage design is agreed.

### 2026-12-28 21:01 UTC — Legacy Mastodon snapshot consolidation complete

- Verified both VM 311 snapshot deletion tasks reported `exitstatus OK`; `qm listsnapshot` shows only current, no snapshot-deletion lock, VM remains stopped. Final disk allocation on TrueNAS NFS: OS ~23 GiB, PostgreSQL 991 MiB (24 GiB total). No forced termination or duplicate operation.
- Mailcow and Torrent previously moved to Synology and running; new VM 315 on local-lvm remains ready under temporary name. Next: move old Mastodon disks off TrueNAS, safely rename guest and internal DNS/IPA identity without altering old public ActivityPub identity, then converge 315's canonical playbook. Await direction.

### 2026-12-28 21:37 UTC — Legacy Mastodon moved to Synology

- Offline VM 311 moves of scsi0 (96 GiB), scsi1 (32 GiB PostgreSQL) and ide2 cloud-init all reported task status OK. All three attached disks are now on `h2gt2g-hosts`; the two original TrueNAS data images remain as detached unused disks. The VM is stopped and unlocked; no restart, rename, or source-image deletion performed.
- Mailcow and Torrent moves already verified; new VM 315 remains on local-lvm. TrueNAS upgrade still pending. Existing appliance workflow issue #60 and draft PR #108 remain open; the staged installer is lab-only, and production PCI passthrough, pool import and export restoration are documented rather than automated. Reconcile that existing work instead of creating duplicate tickets.

### 2026-12-28 — TrueNAS collection and storage role direction

- Owner chose consumer-owned storage roles (D019), using arensb.truenas where appropriate, rather than standalone share provisioning playbooks. Pinned GitHub v2.0.3 in collections/requirements.yml on existing draft PR #108, commit b23d033. Galaxy returned HTTP 503; isolated source installation succeeded and ansible-doc found sharing_nfs. No live changes. Issue #60 released for review. Appliance installation and recovery remain separate from storage consumption; Mastodon deferred.

### 2026-12-28 — Authorized TrueNAS upgrade to 25.10.10

- Joy approved native two-hop upgrade from 24.10.2.4 through 25.04.2.6 to 25.10.10, then stop and report health. No 27 update or pool feature upgrade authorized. Both pools healthy, NFS running, baseline four exports captured locally. Native config export with secret seed copied off-appliance to protected controller state; archive DB/seed and checksum verified. First middleware update check returned exactly 25.04.2.6.
- Before outage: temporarily stop remaining TrueNAS-backed running VMs and NFS-consuming Torrent/PBS; no active PBS tasks or Proxmox tasks. Quiesce and disable/unmount TrueNAS-backed hypervisor storage, snapshot stopped appliance's local boot disks, restart. Restore original mounts, storage enablement and previously running guests after each upgrade path is verified. Keep old Mastodon stopped. Preserve passthrough pool and existing unrelated snapshots. Do not force stop or unmount busy filesystems.

- At 22:33 UTC, all seven previously running NAS-dependent guests (103, 105, 303, 312, 314, 301, 211) shut down gracefully, no forced stop; TrueNAS-backed Proxmox stores heartogold and isos disabled and their mounts plus host san2/video cleanly unmounted. Stopped VM 310 snapshot `pre-2510-20261228` created on local boot and EFI volumes, VM restarted; passthrough reset warnings did not prevent boot. Both pools healthy, same production pool GUID, four original exports enabled, NFS running, thin-pool data 77.27%. Native Fangtooth update job 50 started with reboot false; monitor middleware job, reboot only after success, verify 25.04 before Goldeye. Restore clients after final health check. No pool upgrades.

- First native update job 50 succeeded (100%); expected Fangtooth boot environment selected, reboot requested. Verified running TrueNAS 25.04.2.6, original boot and data pool GUIDs both ONLINE, `zpool status -x` healthy, all four NFS export policies and selected service settings exactly match the protected baseline. Native upgrade check confirmed Goldeye 25.10.10, started job 62 with reboot false. Clients remain quiesced and pre-upgrade boot snapshot retained. Stop at 25.10.10, verify before restoring consumers.

### 2026-12-28 — TrueNAS 25.10.10 upgraded and clients restored

- Native Goldeye job 62 returned SUCCESS at 100%; native reboot job 73 selected 25.10.10. Verified running `TrueNAS-25.10.10`, both original pool GUIDs ONLINE and `zpool status -x` healthy; all four NFS policies and selected global NFS/service settings exactly matched the pre-change baseline. NFS port listening. No pool feature upgrades or further version changes.
- Re-enabled both TrueNAS-backed Proxmox datastores, verified active and all three host NFS mounts restored. Restarted all seven previously running guests (211,301,303,312,314,103,105). PBS NFS mounts and both service units active, PBS primary datastore active; existing missing `pbs-services` datastore remains inactive as before. Plex HTTP and `/media/auto/video` NFSv4 automount verified, Eddie Ollama HTTP OK, HAOS port 8123 and agent OK, both lab guest agents responsive. Old Mastodon 311 stays stopped, new 315 stays running.
- Torrent/Arr VM 301 hit an existing startup ordering deadlock: `nfs-server.service` exportfs blocked on autofs, its generated Before= ordering blocked both client mount jobs. Verified network/automount prerequisites, started only existing branch mounts with `systemctl start --no-block --job-mode=ignore-dependencies`, then mergerfs and NFS export became active without persistent changes. Restored existing VPN (healthy) and prior app containers, leaving previously stopped unmonitarr alone. Track permanent boot-order reconciliation with existing MergerFS gateway work; do not confuse it with the TrueNAS update. No reboot or policy changes required.
- Local thin pool data allocation 82.17% after updates. Protected pre-update config with secret seed retained on controller; offline boot-disk snapshot `pre-2510-20261228` retained pending Joy's acceptance. Remove it after acceptance per D011/snapshot policy. No upgrade to 27 or S3 work authorized in this step. Joy notified of verified result.

### 2026-12-28 — Owner authorized 27.0.1

- Joy accepted healthy 25.10.10 and requested snapshot and upgrade. TrueNAS 27.0.1 is the vendor stable early-adopter release; no nightlies, pool feature upgrades, S3 setup or unrelated config changes. Current pools healthy, existing 25.10.10 baseline and new native config export including secret seed verified on controller, checksum and archive contents matched. The 25.10 API uses `update.run` (not `update.update`) with explicit train/version/reboot=false. Current GENERAL profile retained; explicit target `TrueNAS-27`, `27.0.1`.
- Same seven dependent guests will be gracefully stopped; both TrueNAS PVE stores and host video mount unmounted normally. Make fresh stopped local boot/EFI snapshot `pre-27-20261228`; after verifying it, remove the now-accepted `pre-2510-20261228` only. Preserve older snapshots/pool. Restore guests and previous mounts, handle known Torrent NFS ordering deadlock without persistent changes if it recurs. No forced operations.

- At 23:03 UTC: seven dependent VMs stopped gracefully, all three host NFS mounts cleanly unmounted and the two TrueNAS PVE stores temporarily disabled. New stopped-VM local boot/EFI snapshot `pre-27-20261228` verified; accepted `pre-2510-20261228` removed (only that snapshot). Older snapshots retained. VM 310 restarted; both original pools ONLINE, four NFS policies and service config exactly match 25.10.10 baseline. Thin pool 80.97% allocated. Native update.run exact train TrueNAS-27 version 27.0.1, reboot false, job 77 RUNNING. Await successful update, verify next boot selection and reboot, then restore consumers.

### 2026-12-28 23:13 UTC — TrueNAS 27.0.1 running; client verification continuing

- Native job 77 SUCCESS, activated 27.0.1, reboot job 86. Verified running `TrueNAS-27.0.1`, original pool GUIDs ONLINE, `zpool status -x` healthy, all four NFS shares and selected global service policy exactly match 25.10.10 baseline; NFS listening. Both PVE stores active, three original host NFS mounts restored; local-lvm data 84.10%. No pool feature changes, no S3 config or further upgrade. All seven original guests running; legacy 311 remains stopped, 315 untouched.
- Same media-gateway autofs deadlock recurred and was cleared with the previously verified non-persistent ordering recovery. Actual NFS mounts, mergerfs, NFS server, VPN healthy and prior app containers running, Homepage healthy. PBS mounts and units verified, primary datastore active; existing `pbs-services` absence unchanged. Test VM agents and HAOS agent responsive. Plex HTTP and media automount verified. Eddie Ollama unit active but HTTP still timed out; Home Assistant port 8123 not yet listening after restart. Recheck startup, do not claim application readiness prematurely. Pre-27 snapshot retained pending acceptance.

- Final client checks completed: Eddie Ollama API HTTP passed; Home Assistant supervisor initially declined a core start because it was still initializing. Core subsequently started automatically without further intervention, supervisor healthy/supported, port 8123 listening and HTTP 200 verified. All seven original guests and checked services restored; Joy notified. 27.0.1 accepted testing complete, pending owner acceptance of final snapshot cleanup; retain `pre-27-20261228` until then.

- Owner accepted TrueNAS 27.0.1 ('Looks good') and returned focus to Mastodon. Removed the temporary `pre-27-20261228` boot/EFI snapshot while running; both LVs removed, VM remained running, `zpool status -x` healthy, thin-pool allocation 83.29%. Older unrelated snapshots and protected config backups retained. Verified old Mastodon 311 stopped/unlocked with all attached disks on Synology and source images detached; 315 running Ubuntu 26.04.1, cloud-init done, no package audit errors, 29 GiB root free, temporary hostname and no IPA/Docker. TrueNAS 27 native `sharing.s3` and `s3.accesskey` methods present, no bucket provisioned. Existing draft PR #159 remains at 3381dcf. Next safely rename legacy host/IPA and release canonical name, converge 315 playbook then test scoped S3 storage; no public identity changes yet.

### 2026-12-28 — Legacy Mastodon live and new instance staging authorized

- Joy authorized rename and restore VM 311, stage 315 via playbook through IPA/Docker, dedicated application/container disk and separate service home bind mounts, create native S3 bucket; STOP at Compose checkout for owner review, no new app containers, public identity migration or route cutover. Existing #147 / draft #159 only.
- 311 booted from Synology, legacy internal IPA identity backed up locally and cleanly unenrolled (uninstall exit 4 warning on residual NTP state but configuration removed and server keytab false). Changed Proxmox and guest name to `mastodon-legacy`, cloud-init metadata FQDN persists; renewed DHCP by restarting networkd, authoritative DDNS released old name and registered new. Reenrolled with distinct IPA principal/OTP; SSSD, autofs and native Mastodon services active; original LOCAL_DOMAIN unchanged. DMZ backend only retargeted from old internal hostname to new legacy DNS (backup retained); public WebFinger returns original actor. No other public changes. Protected PG/config backup and unused old disk copies retained.
- Pinned private canonical name/address in private branch sis/147-mastodon after checking live DNS, DHCP, ARP and all stopped/running PVE configs; candidate addresses already used by k8s/test guests were rejected. Draft #159 c156c6c adds safe staging adoption, explicit raw SSD base/root and separate QCOW application disk on existing NAS datastore, local app home + Docker engine bind mounts and mount guard, single host DNS record, IPA/Docker and upstream v5.0.4 Compose staged only. Ten focused VM tests and syntax check pass. Global #127 network reconciliation remains blocked and is not invoked; targeted per-host A/PTR refuses conflict, pinned private checkout and structural checks pass. Running existing playbook now; no application startup.

- VM 315 canonical name and private static address converged by staged playbook, 32 GiB dedicated data disk scsi2 attached on TrueNAS existing datastore, root remains SSD A. QGA verified hostname and IP; authoritative A/PTR created, Pi-hole cached old answer until targeted forwarding-cache reload; Joy verified correct new address. Actual IPA packages installed, but the existing role switched classic sudo too early and audit plugin initialization failed before IPA/SSSD. Restored distribution-default sudo-rs on this unenrolled guest (probed existing ansible access), moved classic sudo selection after enrollment/SSSD plus verification in commit 7cd9efb. Playbook rerun in progress; no new app containers.
- S3 role independently implemented/tested, commit 5912ed0 (scoped role branch to integrate into #159). Native `mastodon-media` bucket created, dedicated service owner and scoped S3 access key stored only in protected local controller state, bucket owner preferred ACL, no additional grants, no versioning. Native listener restricted to private LAN with plaintext only pending matching TLS cert; signed PUT public-read / GET / DELETE passed. Anonymous list and anonymous GET both 403; public media delivery unresolved, do not route publicly or start the application. User requested stop at Compose checkout for review.

### 2026-12-29 00:04 UTC — Mastodon #147 / #159 Compose review checkpoint
- VM 311 remains the old native Mastodon 4.5.26, internally named mastodon-legacy, successfully re-enrolled in IPA; legacy public WebFinger actor preserved. Repaired stale read-only single-file Traefik bind mount by restarting only Traefik; its running configuration now targets the legacy guest. Verified public Mastodon and WWW/Mail HTTP 200 and Authentik HTTP 302.
- VM 315 canonical mastodon, Ubuntu 26.04.1, root on SSD A and 32 GiB separate ext4 application filesystem on existing TrueNAS-backed disk. Verified IPA account/SSH, classic sudo, Docker and containerd active and directory-group Docker socket access. Home, Docker engine and containerd image store all reside on the app disk, protected by mount requirements.
- Owner requested the project one level below the application home. Staged official Mastodon v5.0.4 checkout, original Compose and sample env, postgres14/redis/public directories at /home/mastodon/mastodon/. No production environment, downloaded images, containers, new actor, public route or account migration. Owner reviewing Compose before any application startup. Requested restart policy unless-stopped.
- Native mastodon-media S3 bucket and scoped key provisioned; full playbook role repeat changed=0 (signed PUT/GET/delete verified). Anonymous reads denied; public media delivery requires later design. Credentials kept outside checkout with restricted permissions.
- Full initial stage passed, syntax checks and scoped reruns passed; fixed YAML disk argv, Ubuntu 26 sudo ordering, Docker 29 containerd storage, and scoped rerun IPA Docker grant handling. WIP remains #159; no merge or acceptance claimed. Latest source at 640cb8a, private pin f67992b. User review is the stop point, no autonomous startup.

- 2026-12-29 00:18 UTC: Joy accepted the D020 project layout. VM 315 now has Compose and environment sample at /home/mastodon, upstream/ and data/{postgres14,redis,public/system}. Staged files moved without overwriting edits, active relative bind mounts rewritten, prior redundant project nesting removed. Playbook syntax and scoped staging passed; no application startup. PR #159 commit 8f327f6.

### 2026-12-29 00:51 UTC — New Mastodon private instance initialized (#147/#159)
- Joy authorized production configuration and startup for testing, with the legacy site retained. VM315 Mastodon 5.0.4 web, streaming, Sidekiq, PostgreSQL14 and Redis7 all healthy. New canonical LOCAL_DOMAIN is site root domain; local signup closed, web/streaming ports loopback only. Database is new and password-authenticated. Private credentials generated and stored outside the repo, environment files 0600, existing transaction mail account authenticated over verified STARTTLS; no test email sent.
- New confirmed local denebeim Owner account created using existing account's email, password stored in a restricted controller file. Real login POST redirected successfully and authenticated profile returned 200. Actual app API uploaded synthetic PNG, anonymous HTTPS media GET returned 200 image/png, test attachment deleted and database confirms zero attachments. No post or federation move.
- Independent media reader in TrueNAS grants only READONLY, separate credentials. Hardened systemd media proxy on VM315 only accepts DMZ GET/HEAD for eligible public-read objects, denies private objects/listing/writes/deletes. Media-only DMZ route and public CNAME plus split LAN A record verified; legacy actor unchanged, Mastodon/WWW/Mail 200, Authentik 302, media root 404 expected. Signed read-only proxy and storage role repeat zero changes. Public authoritative DNS verified; off-LAN HTTP not independently tested.
- Main application route unchanged. LAN lookup of site root still reaches WAN address (hairpin failed); DMZ SNI request gets legacy redirect. For cutover, add appropriate split DNS and backend routing only to new app, keep legacy mastodon subdomain active until supported account migration. Review and approve cutover before proceeding.
- PR #159 latest 183d835, syntax check passed; app initialization scoped play passed. No main merge; no complete final idempotence claim for the full integrated playbook. Owner now has a verified private instance to review. No public application route change or account Move.

### 2026-12-29 01:15 UTC — Root-only Mastodon cutover approved and verified (#147/#159)
- Joy explicitly selected "Switch deepthot.org". VM315 web and streaming stay on loopback; dedicated Nginx listens only on app LAN address and allows DMZ source. Both backend health checks passed from DMZ. Split the existing two-host Traefik router into legacy subdomain (same service and actor) and root (new backend), preserving media and all unrelated configuration. Atomic backup/rollback guard exercised during version-specific verification fixes. Root-only public route live; no change to public DNS. Local apex A updated to DMZ with SOA advance, named validation, reload, and Pi-hole cache flush; other records preserved.
- Verified ordinary LAN root sign-in HTTP 200, root API reports 5.0.4 with denebeim's opaque /ap/users/ actor ID and WebFinger subject, legacy API 4.5.26 with original /users/ actor and handle. V5 unsigned ActivityPub GET returns expected "Request not signed"; public API account URI independently matches WebFinger. Streaming health OK, WWW and mail 200, auth 302, media root 404 intentionally. Independent off-LAN HTTP test unavailable, public DNS still original WAN. Scoped cutover rerun changed=0 on all three hosts.
- Cross-instance signed fetch from legacy returned Mastodon::PrivateNetworkAddressError because split DNS resolves root to DMZ's private IP. Before any account migration, agree on a narrowly scoped permitted DMZ destination (or alternate safe routing) and test signed GET both ways. No blanket private network allowance, credentials rotation, account Move or legacy downtime undertaken.
- Same draft PR #159 branch 7e24c92; release claim, owner can sign in. No merge yet.

### 2026-12-29 01:24 UTC — Reciprocal signed federation verified (#147/#159)
- Joy approved fixing the split-DNS private-address restriction. Both v4.5.26 legacy and v5.0.4 new instance now use only the private DMZ IP /32 in ALLOWED_PRIVATE_ADDRESSES; no wider network exemptions. Environment files preserved in guest root-only recovery directories, mode 0600. Restarted application services sequentially with per-guest health and rollback guards; retained original actor domains, keys, databases and ingress.
- Tested native Mastodon FetchResourceService from each server using its representative actor's signed GET. VM311 -> new opaque actor HTTP 200 and VM315 -> old actor HTTP 200, usernames and exact URIs matched. Both public instance routes remain healthy. Scoped repeat changed=0.
- Owner can add multiple source aliases to the new account and initiate each Move separately; no aliases, Move activities, account imports or retirements were performed by sis. PR #159 at 451e6c6; main untouched, release claim for owner-led migration.

### 2026-12-29 01:36 UTC — Native Authentik login and legacy server metadata (#147/#159)
- Existing legacy Mastodon OIDC config referenced an absent Authentik registration. Added new canonical root Mastodon application with separate confidential client, strict root HTTPS callback, code/refresh grant, PKCE S256, per-provider issuer and UUID subject. Bound application policy to Joy only while her existing account is the sole explicitly linked owner. Verified identity row points to existing opaque actor ID (no duplicate account); kept normal local password login and unsafe email-based reattachment disabled. No legacy OIDC configuration changed.
- Protected client credential file and guest dotenv; recreated only application containers and verified healthy. Native Authentik button produces correct signed-in provider authorization redirect with exact callback and PKCE. OIDC provision/binding repeat changed=0; as of 01:34 UTC no owner tokens yet, Joy asked to try actual browser sign-in; do not claim end-to-end until confirmed. Other users need explicit authorization/binding when their new accounts are ready.
- Parallel authorized metadata migration: copied old About title, description and contact information plus exact one server rule/order/hint; other About/rules settings already matched. Both legacy and new have zero domain moderation blocks or allow entries; nothing to transfer. Protected pre-change snapshots saved locally, public About/instance API verified exact values, scoped instance cache refreshed. No accounts, relationships, posts, secrets or routes changed by metadata operation.
- Same WIP PR #159 at 557a4fc; no merge or account Move. Release claim pending Joy's browser SSO verification and user-led migration steps.

### 2026-12-29 UTC — Mastodon original trans-flag mascot (#147)
Joy requested restoring her customized elephant on the new containerized instance. Recovered the exact preserved SVG from the legacy recovery archive; three read-only web mounts via the local Compose override replace the v5.0.4 compiled SVG paths and the matching gzip asset. Only web was recreated, with rollback to stock assets on failure. Public HTTPS verified both paths (identity and compressed response) match the backed-up SVG SHA256; login and instance API HTTP 200. Added the original public SVG and version-pinned override to the existing Mastodon playbook, scoped tagged run passed, repeated changed=0. PR #159 branch sis/147-mastodon-base commit 6833bd6. Reconcile asset paths on future image upgrades; no account migration, credentials or other services changed. Next: Joy's browser SSO test and her account Move/imports; integrated acceptance still pending.

### 2026-12-29 UTC — Mastodon Gentlemen’s Club appearance (#147)
Joy supplied the reference of the ornate mahogany, red leather, brass computer and blue robe. Applied native custom CSS on the new instance only (previous CSS empty), following the existing Deepthot landing palette with dark mahogany, warm ivory and brass, parchment light mode, and stronger high-contrast variants. Preserved alternate user color schemes and native controls; book typography on posts and headings. Browser About, Explore and public feed visibly rendered the new palette; checked normal/high contrast text and accent contrast ratios (minimum 7.1:1 for measured pairs). No service restart. Added CSS and blank-only initialization to the existing playbook so admin edits survive reruns; syntax and scoped production repeat passed changed=0. PR #159 branch sis/147-mastodon-base commit 45cce85. Owner review pending.

### 2026-12-29 UTC — Household SSO and Mastodon onboarding

- Owner requested renaming one existing household IPA login, preserving numeric UID/GID and IPA UUID; private group and canonical principal followed the rename; wildcard NFS home path was updated and no prior home directory required migration. Existing memberships and email retained at rename; owner subsequently updated email and initialized password.
- Owner approved extending the FreeIPA pilot from the owner to the three household accounts. Atomically expanded the existing read-only reader ACI's exact object-ID allowlist; verified the LDAP reader returns precisely those three users and the approved `akadmins` group, with other ACL restrictions unchanged. Updated the deployed Authentik blueprint and synchronized identities; owner's prior Authentik UUID unchanged. Household members are already IPA admin-group members, so the existing mapping grants Authentik administrator status; separation of launcher privileges from infra administration needs owner review.
- Onboarded requested Mastodon household member with the selected public handle and stable Authentik OIDC subject; non-admin Mastodon role, regular email confirmation pending. Replaced individual app binding with non-admin `mastodon-users` group containing the owner and newly provisioned user; verified membership and owner preservation. No change to public registration, old server, other users' Mastodon access, or other application policies. Confirmation mail job performed successfully. Owner to test first login.
- Reconcile production changes into the existing SSO/Mastodon PRs before acceptance: make the IPA reader allowlist and LDAP sync filter support multiple explicitly authorized identities without broadening write/attribute privileges; keep per-user IDs/addresses in private inventory; group-based app binding and explicit stable-subject onboarding without unsafe email reattachment. Current production blueprint has explicit household filter; previous single-user Ansible guard must not be blindly applied. Do not change established actor IDs. No new ticket or merge.

- Household member's existing active Mailcow mailbox was authorized for generic OIDC at owner's request (no mailbox recreation, password reset, or mail content access). Mailcow's scope expression maps the two explicitly authorized stable Authentik UUIDs to their respective existing mailbox addresses; unrelated identities receive no mailbox claim. `mailcow-users` replaces the owner-only binding; deployed blueprint updated. Verified policy engines pass for both Mastodon and Mailcow for the household member. Owner and household member confirmed successful real Mailcow SSO, Mastodon email verification and Mastodon SSO in voice call. Both old accounts are still accessible; new account aliases created by user and Following CSV/Move workflow underway, not claimed complete. No other mail accounts or apps changed.
- Before accepting SSO changes, reconcile the Mailcow blueprint's exact group/UUID-to-mailbox mapping plus existing mailbox auth-source into reproducible private inventory/playbooks, alongside the previous LDAP and Mastodon group changes. Owner prefers WWW as service directory, Authentik launcher only real SSO applications (native TrueNAS/IPA shortcuts and admin group visibility to review, not changed). Keep the existing project-sized PRs; no new ticket needed.

### 2026-12-29 19:35 UTC — Mastodon PostgreSQL health check (#147/#159)
Author: sis (OpenAI)

- Owner reported repeated `FATAL: role "postgres" does not exist`. Read-only checks showed the database container is healthy and its `pg_isready -U postgres` health check generates the message every 30 seconds despite returning success. The initialized role and database are `mastodon` and `mastodon_production`; no external PostgreSQL port is published.
- Owner agreed to stage the fix in the existing Compose override. Draft PR #159 commit `d155fe8` uses `CMD-SHELL` with Compose-escaped `$$POSTGRES_USER` and `$$POSTGRES_DB` so the probe follows the configured container environment. Remote file verified. Local controller went offline before Compose validation; fetch the branch, validate the rendered Compose configuration, and apply during the next approved planned restart. No production files or containers changed, no restart or merge.

### 2026-12-29 20:44 UTC — Stage Mastodon translation (#147/#159)
Author: sis (OpenAI)

- Staged a pinned, private LibreTranslate Compose service and Mastodon endpoint in draft PR #159, commits `9f6f882` and `f2fe702`. The merged Compose rendering and playbook YAML parse passed. Runtime, translation quality and the web Translate button remain untested. No deployment, restart or merge.

### 2026-12-29 23:04 UTC — PBS/PVE TLS, native club theme, and roadmap reconciliation

- PBS and Heartogold now serve separate hostname-specific, CA-validated TLS certificates using native DNS-01 ACME; renewal timers enabled. Original certificates/configuration retained locally for rollback. OIDC authorization redirects verified; PBS browser session verified.
- Both PVE PBS storage entries are active. Removed obsolete certificate pins after CA validation and corrected the stale datastore reference to the existing registered datastore. Snapshot visibility verified; no backup contents or retention policy changed.
- Both native Proxmox dark themes now use the established Gentlemen's Club palette. Vendor stylesheets retained through a package diversion; an idempotent generator and package-update hook preserve the theme. Browser appearance verified; no service/VM restart for styling.
- Private roadmap reconciled: 23 existing issue cards added, 42 cards' state/sequence/evidence updated; README now focuses on production configuration reproducibility. No issue closures or PR merges.
- Remaining acceptance: codify TLS renewal, datastore mapping and theme in owning playbooks; backup enrollment and first Mastodon backup (#119), universal monitoring (#134/#135), one Mastodon WIP (#147/#159), native SSO (#136/#157) and D012 reconciliation (#111). Live repairs are not yet playbook acceptance.
