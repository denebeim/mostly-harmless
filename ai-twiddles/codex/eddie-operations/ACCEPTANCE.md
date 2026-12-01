# Observed acceptance — December 1, 2026

Author: OpenAI Codex

## Working

- Verified Eddie VM identity and its current public host key through trusted
  Proxmox guest-agent access. Refreshed only the controller's Eddie address and
  FQDN SSH entries, with a private original-file backup. Strict SSH then passed.
- Existing local Qwen initially served 4,096 context tokens. Hermes rejected an
  attempted 16K pin because this installed release requires at least 64K.
  A separate qwen3.5:eddie-operations preset now serves 65,536 tokens.
- Ollama reported 5,221,918,964 bytes of GPU residency (about 4.86 GiB) and the
  same total loaded size: the preset fit entirely on the 8 GB K5200 during
  this test. This is one observed load, not a future concurrency guarantee.
- A real Hermes terminal call printed the synthetic acceptance marker, returned
  exit 0 and appeared in the shared command log through the configured hook.
  Cold elapsed time was 165.2 seconds, including two model calls. The final
  warm model call took 15 seconds.
- A real delegate_task spawned one child using the same local model. The child
  read the worklog, correctly identified the November 30 Eddie central TLS
  preflight and its pending certificate-publication/reload task. The parent
  returned the child result. Total elapsed time: 281.2 seconds; delegation:
  203.76 seconds. Child used five model calls and four tool turns, including
  more reading than the bounded request needed.
- Finite one-shot acceptance joined the child synchronously, as documented.
  Interactive background delegation and steering have not been accepted yet.
- Logging integration probes preserved quoted text, stdout/stderr, exit 7 and
  a failed pipeline. Canonical whole-shell wrapping was not nested.
- Installer syntax and Eddie's existing Ansible playbook syntax check passed
  with private direnv settings. No maintenance playbook was applied.

## Installed interface and limits

Dedicated laptop profile: ~/.hermes/profiles/eddie. Application menu entry:
Eddie Operations. Inference stays on Eddie; tools execute on the laptop.
The default profile's model/settings and LibreChat website are unchanged.

Desktop's obsolete global SSH route and actual shared gateway registry were
backed up and selected to local. All saved connections were retained. The
desktop starts, but auto-connect attempts to obsolete saved remote entries still
emit warnings. The local gateway multiplexer reports running. Visual desktop
chat acceptance, voice input, approvals, interactive steering and long-running
disconnect survival remain unverified; do not equate CLI acceptance with them.

The small model is slow and sometimes inefficient. Do not treat it as a tested
replacement for complex autonomous infrastructure decisions. One worker at a
time is configured to respect the 8 GB GPU. No paid inference or cloud fallback
was enabled. No Codex app-server routing or OpenCode installation was performed.

## Audit note

One initial setup heredoc had a quoting error. Its wrapped Python failure was
logged; the trailing shell-parser diagnostics ran outside the wrapper before
correction. No intended files were written by that failed attempt. Subsequent
commands returned to wrapped execution. This is a capture gap, not a claim of
complete machine-wide logging.

## Later project

Keep Eddie's personality at https://eddie regardless of the agent underneath.
Joy explicitly deferred endpoint/personality rearrangement. This experiment
does not add task tools to LibreChat.
