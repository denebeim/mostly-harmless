# Hermes proposal test drive

Joy requested an Eddie-local, unprivileged research run that survives laptop
shutdown and writes a concrete proposal without implementing it.

The operator prepares the public clone at
/opt/data/eddie-test-drive/mostly-harmless inside the existing Hermes container.
The host bind mount is /opt/hermes/data, on Eddie's local ext4 root disk.
No laptop or network home is needed. Container/host restarts end the running
tmux process; reports and session checkpoints persist on disk.

The branch containing this prompt is codex/hermes-test-drive. The existing
task-capable profile experiment is separately published on
codex/eddie-operations (PR #50). Neither branch is merged into main.

## Bootstrap when missing

Run from the controller through its existing shared logger, using SSH to Eddie
and docker exec as hermes. Clone this public branch into the path above, never
into an NFS home. Refuse a pre-existing nonempty directory that is not the
expected Git clone. Configure origin's push URL to disabled://local-only.
Fetch work-log and codex/eddie-operations as read-only reference refs.

Once cloned, use the clone's own scripts/log-session.py for command capture.
Run prepare.py through it. This prepares only an isolated profile and output
directory. It verifies an existing local 64K model preset rather than creating
or downloading one. It does not start the agent.

## Start and attach from Joy's laptop

Start once:

    ssh -F /dev/null denebeim@eddie.local.deepthot.org 'sudo -n docker exec -u hermes hermes python3 /opt/data/eddie-test-drive/mostly-harmless/scripts/log-session.py python3 /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/launch.py start'

Attach to the TUI:

    ssh -F /dev/null -t denebeim@eddie.local.deepthot.org 'sudo -n docker exec -it -u hermes hermes tmux -L eddie-proposal attach-session -t proposal'

Detach with Ctrl-b, then d. The task keeps running on Eddie. Closing SSH or
shutting down the laptop does not require copying any work files.
Attach again using the same command. Do not start duplicate agents.

The TUI display is not routed through the line-oriented command logger.
Agent terminal commands use the fail-closed logging hook and append to the
remote clone's chat.log. This is command capture, not a TUI screen recording.

## Resume after an agent/container/host restart

Use launch.py resume in the same way as start above, then attach. In the TUI,
tell Hermes to read output/CHECKPOINT.md and PROMPT.md before continuing.
An ended pane is retained so failures remain visible. No automatic restart,
resume or completion guarantee is claimed.

## Outputs and guardrails

Read PROMPT.md and ../AGENTS.md. Reports go under output/:
REPORT.md, PROPOSAL.md, RUNBOOK.md, ACCEPTANCE.md and CHECKPOINT.md.

No pushes, deployments, production SSH, credentials, package/model installation,
paid requests or Ansible execution are authorized. The agent receives terminal,
file and task-list tools only. The existing container has no host Docker socket
or Joy's home mounted, but prompt instructions/profile settings are not a hard
OS isolation boundary. A future hardened worker design belongs in the proposal.
