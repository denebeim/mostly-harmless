# Deepthot handoff — 2026-12-04

Author: OpenAI Codex

## Current resume point

- Production DNS is standalone BIND on Services; Kea provides DHCP there.
  Pi-hole's filtering/front-end role must not be confused with DNS authority.
  IPA provides identity and automount services; the isolated lab's IPA DNS
  proposal does not authorize a production DNS/DHCP migration.
- The golden-image workflow is on main through PR #55 and the acceptance merge
  in PR #64. New VM declarations default to Ubuntu 26.04 LTS and first-boot
  package upgrades, with the documented opt-out.
- Debian image acceptance completed. Corrected separate-/boot Rocky validation,
  worker commissioning and bootstrap-access review remain tracked in the
  [roadmap](https://github.com/users/denebeim/projects/2). Source acceptance does
  not establish that those deployments or tests are complete.
- Read [CONTROLLER.md](CONTROLLER.md) and
  [the authoritative decision record](https://github.com/denebeim/mostly-harmless/blob/work-log/docs/decisions.md)
  before changes. Use the owning configuration and private inventory for exact
  operational endpoints. No live verification or configuration change was made
  while updating this handoff; dated observations remain observations.

## Historical checkpoint — 2026-11-08

The following section records the November 8 checkpoint. Its service status and topology are historical, not current operating guidance. Use the December 4 summary above and verify live state before changes. WORKLOG.md records the sequence. The private log appends at /home/denebeim/projects/mostly-harmless/chat.log (0600, ignored). Watch it with `tail -F` and run commands through `python3 scripts/log-session.py COMMAND ...`; keep secret tasks silent.

- Working repo: /home/denebeim/projects/mostly-harmless. Reference: /home/denebeim/ansible/deepthot-configuration. Use `.venv`, the private `.envrc`, and explicit `-F /dev/null` SSH options when needed. Do not commit inventory credentials, Pi-hole TOML, keys, or logs. The Docker migration and Desktop report are on main via PR #7 (squash fdec47d). Central IPA Docker policy is tracked in issue #8.
- #3 completed by PR #6, squash d0849ca800dc8ecf3e1e9d4e27da1cdc877b555d. Shared VM declaration/role changes passed 13 tests, syntax, and real no-role and Docker-only test guest reruns with zero changes. No upgrades. VM 8314 and storage released, no IPA host existed, test SSH trust files removed. Fresh IPA-only enrollment has not been retested.
- Eddie VM 314, 192.168.42.132, Proxmox heartogold, K5200 at 0000:81:00, Nvidia 470 driver with Ollama Vulkan. LAN Ollama 11434 is intentional. Pi-hole (192.168.42.2) serves local.deepthot.org; Cloudflare serves deepthot.org. IPA (192.168.42.4) is for identities/automount. Joy's passwordless SSH login and home /nethome/denebeim verified; SSSD reported the IPA domain online. Both hermes.local.deepthot.org and eddie.local.deepthot.org resolve to Eddie. Eddie’s host-local Docker membership remains only hermes; IPA group docker-admins separately authorizes passwordless sudo docker. Future DHCP work should reserve VM MACs centrally; Eddie is static for now.
- #4 verified live: Hermes image is pinned; GPU device nodes were verified before cutover. Local account UID/GID 1001, Docker group only hermes. Container data lives at /opt/hermes/data with default and local profiles. Native source/data remains in /home/hermes/.hermes and native systemd services were stopped for copying. The named gateway command failed because this build multiplexes profiles. The shared gateway serves both profiles; the local Hermes prompt passed and the configuration-only repeat reported changed=0. Ollama was at 100% GPU, and the LAN model list passed. Gateway callback listener is loopback at 8642; no dashboard/browser-workspace listener, no host Docker socket in the container. Native files remain for rollback.
- Rollback if necessary: on Eddie stop the Hermes Docker container first (`sudo docker stop hermes`), then start the native `hermes-gateway.service` and restore the previous enablement of `hermes-cron.timer` if required. Keep host Ollama running. Verify service status before declaring rollback successful. Don't run the old one-off playbooks.
- #5 recommendation and verification plan: HERMES-DESKTOP.md. Laptop remains authoritative. Actual Desktop SSH session and performance comparison remain future acceptance steps.

- #8 live policy: IPA POSIX group `docker-admins` includes `denebeim`; enabled sudo rule `docker-admin-access` allows `/usr/bin/docker` as root with `!authenticate`, order 100, directly scoped to Eddie, Mailcow and Mastodon. The temporary host group was removed after direct host matching worked. From a fresh SSH as `denebeim`, `sudo -n /usr/bin/docker ps` succeeded on Eddie. No Docker TCP endpoint was added. A new enrolled Docker VM is added by the tagged Docker role with a valid controller IPA ticket. Revocation starts with IPA group membership and is subject to SSSD cache refresh.
- Mailcow and Mastodon had full root disks. SSSD failed to restart with ENOSPC; clearing regenerable APT package archives and indexes restored both services. No Docker app data or logs were removed. Durable disk headroom remains urgent. Mailcow cannot currently resolve `ipa.local.deepthot.org`; Mastodon resolved it and reached LDAP but passwordless Docker still requires an affirmative test. Do not clear identity caches wholesale or restart SSSD on a full disk. Mailu has local IPA settings but no matching directory host record. DMZ is intentionally outside IPA until its access design is decided. Jenkins and valheim.bad were stopped; check identity before adding. See #8 for the remaining rollout.
