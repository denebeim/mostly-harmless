# Prepared on Eddie — December 1, 2026

Author: OpenAI Codex

- Cloned the published codex/hermes-test-drive branch into the documented
  Eddie-local persistent directory. Fetched work-log and codex/eddie-operations
  reference branches. Configured origin's push URL as disabled://local-only.
- Verified the container runs Hermes as UID 1001 and its data bind mount is on
  Eddie's ext4 root disk, with about 21 GB available at inspection.
- Created only the separate eddie-proposal profile and initial output checkpoint.
  Model route is local custom Ollama with the existing 64K operations preset.
  Terminal/file/todo tools only; no delegation or cloud fallback enabled.
- Verified Python source syntax, local route and fail-closed terminal hook.
- Verified a detached tmux command wrote a disposable local file and its exited
  pane remained. The initial screen-marker assertion failed because the exited
  pane displayed tmux's status banner; the file-based check passed.
- Started an empty TUI on a disposable tmux socket, declined its optional
  telemetry prompt and observed the normal Hermes Agent interface with the
  input box. Closed only that smoke session without submitting a research
  prompt. A real prompt turn and disconnect/reconnect remain untested.
- The actual proposal session is NOT started. Joy starts it with launch.py start
  and attaches using the README command. No deployments or main merges occurred.

Reports will be in output/. The initial CHECKPOINT.md says the agent has not
started. The agent is instructed to produce useful partial reports early and
update that checkpoint throughout the run. Completion is not guaranteed; the
configured 60-turn limit and the 8 GB GPU constrain this test.
