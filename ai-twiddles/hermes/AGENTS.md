# Hermes research area

For this test drive, Joy authorizes investigation and a written proposal only.
These restrictions override broader autonomous deployment/publication allowances.

- Work in the dedicated Eddie-local clone /opt/data/eddie-test-drive/mostly-harmless.
- Write research outputs only below ai-twiddles/hermes/test-drive/output/.
- No pushes, PRs, merges, deployments, package installs, service changes,
  credential changes, model downloads, network changes or production repairs.
- Do not use SSH to production, sudo, Docker administration, Proxmox mutation,
  IPA administration, Ansible execution (even --check), or privileged APIs.
- Do not inspect .env, .envrc, keys, tokens, vaults, browser/session databases or
  private account settings. Do not print environments, credentials or raw configs.
- Use local Ollama only; no paid inference, provider login or cloud fallback.
- Use one worker at most, sequentially, on the 8 GB GPU. Prefer no delegation
  for small research tasks. A child inherits every restriction.
- Log every terminal command through the logger in THIS clone:
  python3 /opt/data/eddie-test-drive/mostly-harmless/scripts/log-session.py COMMAND ARG ...
  For pipelines/redirection use bash -o pipefail -c as the whole child command.
  Do not nest wrappers. The dedicated profile's terminal hook wraps plain calls.
- This remote clone's chat.log is persistent on Eddie. Never truncate, replace
  or commit it. File-tool operations and Hermes internal events are not
  automatically shell-captured.
- Keep facts, assumptions, proposed commands and executed commands distinct.
  Read CONTROLLER.md and HANDOFF.md as historical context, not permission to act.
- If blocked, record the missing resource and a safe next step; continue other
  useful research. Do not fix your environment by changing shared systems.
