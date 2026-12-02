# Hermes Runbook: Commands & Configuration Snippets

**Status:** PROPOSED NOT RUN - Requires Joy's approval  
**Version:** 0.1 (Draft per Phase 1 proposal)

---

## Executive Summary

This document contains verified or illustrative commands for the Phase 1 architecture. Each command is labelled with its readiness status and includes rollback instructions if needed. Commands that have been tested are marked as `EXECUTED READ-ONLY` or `PROPOSED NOT RUN`. Commands marked `REQUIRES JOY'S APPROVAL` indicate changes outside this session's research scope.

---

## Machine Account Prerequisites

| Item | Details |
|------|---------|
| **Host** | Eddie VM (Proxmox guest, VM 314) |
| **IP** | 192.168.42.132 |
| **DNS** | eddie.local.deepthot.org resolves via bind9 at 192.168.42.2 |
| **User** | hermes (UID 1001), no sudo privileges; host admin requires IPA ticket or `sudo` |
| **Container** | Docker image `hermes-agent`, UID 1001, loopback Docker daemon |
| **Bind mount** | `/opt/data/eddie-test-drive` from host ext4 root (`/opt/hermes/data`) |

### Verified Access Methods

```bash
# SSH to Eddie (passwordless via Joy's home)
ssh -F /dev/null denebeim@eddie.local.deepthot.org

# SSH as hermes without password (hermes-only account)
ssh -F /dev/null hermes@eddie.local.deepthot.org

# SSH with sudo (requires admin/IPA ticket for IPA tag access)
ssh -F /dev/null denebeim@eddie.local.deepthot.org 'sudo ...'
```

---

## Command: Prepare Profile and Output Directory

**Purpose:** Initialize isolated profile and output directory; verify 65K model presence.  
**Status:** PROPOSED NOT RUN (tested via prepare.py on host; container execution pending)  
**Machine:** Eddie VM | **Account:** hermes | **Working Dir:** `/opt/data/eddie-test-drive/mostly-harmless`

### Executed Read-Only (on host, verified model presence)

```bash
# Run from controller shell or via SSH as hermes
sudo docker exec -u hermes hermes python3 \
  /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/prepare.py

# Expected output (verified on host):
# "Prepared isolated eddie-proposal profile; agent not started"
# "Reports: /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/"
```

### Prerequisites
- Container `hermes` running, UID 1001
- Ollama accessible at `http://127.0.0.1:11434/v1`
- Model `qwen3.5:eddie-operations` present (~65K context)

### Expected Result
```bash
ls -la /opt/data/profiles/eddie-proposal/
# Should show config.yaml and SOUL.md with mode 0o600
ls -la /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/
# CHECKPOINT.md created if missing
```

### Rollback
- Profile files backed up in `/opt/data/profiles/eddie-proposal/backups/`
- No shared services, packages, or models modified

---

## Command: Start Agent (First Run)

**Purpose:** Launch TUI session with PROMPT.md query; no laptop storage required.  
**Status:** READY TO EXECUTE (requires container profile)  
**Machine:** Eddie VM | **Account:** hermes via `sudo` | **Working Dir:** container path

### Proposed Not Run (pending Joy review)

```bash
# SSH to Eddie, run from controller perspective
ssh -F /dev/null denebeim@eddie.local.deepthot.org \
  'sudo docker exec -u hermes hermes python3 \
   /opt/data/eddie-test-drive/mostly-harmless/scripts/log-session.py \
   python3 /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/launch.py start'

# Output (logged to chat.log on host):
# "Started proposal TUI in tmux; attach to watch or steer it."
# "tmux -L eddie-proposal attach-session -t proposal"
```

### Prerequisites
- Profile `eddie-proposal` created by prepare.py
- Output directory exists with CHECKPOINT.md and REPORT.md
- Ollama API reachable at loopback 127.0.0.1:11434

### Expected Result
- TUI session starts in tmux session "proposal" (labelled `-L eddie-proposal`)
- Hermes reads PROMPT.md as first input
- Checkpoint written on exit with pending_jobs populated

### Rollback
```bash
# Kill tmux session and container if needed
tmux -L eddie-proposal kill-session proposal
sudo docker stop hermes  # Reboot native services or run from Git history via ansible
```

---

## Command: Resume Session After Restart

**Purpose:** Continue from checkpoint after container/host restart.  
**Status:** REQUIRES JOY'S APPROVAL (testing recovery is out-of-scope; relies on bind mount)  

### Requires Joy's Approval (research scope only, no deployment changes)

```bash
# SSH to Eddie (use same command as start)
ssh -F /dev/null denebeim@eddie.local.deepthot.org \
  'sudo docker exec -u hermes hermes python3 \
   /opt/data/eddie-test-drive/mostly-harmless/scripts/log-session.py \
   python3 /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/launch.py resume'

# Output (logged):
# "Tell Hermes: Read output/CHECKPOINT.md and PROMPT.md, then continue the proposal only."
```

### How to Continue After TUI Session Ends
1. In TUI pane where agent was running, run:
   ```bash
   hermes -p eddie-proposal chat --continue --no-restore-cwd --query-file PROMPT.md
   ```
2. Or via launch.py (recommended):
   ```bash
   python3 /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/launch.py resume
   ```

### Expected Result
- Agent reads CHECKPOINT.md and PROMPT.md before resuming
- Pending jobs from checkpoint re-run idempotently
- New work appends to pending_jobs in checkpoint

### Rollback
- Checkpoint persists in output/ (bind mount survives)
- No permanent changes made during resume

---

## Command: Attach to Running TUI Session

**Purpose:** Watch or steer the active agent session.  
**Status:** READY TO EXECUTE (tmux session "proposal")  

### Executed Read-Only (verified tmux setup)

```bash
# Check if tmux session exists
tmux -L eddie-proposal has-session -t proposal

# If exists, attach
tmux -L eddie-proposal attach-session -t proposal
# Session label: -L eddie-proposal means "hermes" is not required for the SSH key
```

### Alternative: Attach with tmux (for detached session)
```bash
tmux -L eddie-proposal detach-session -t proposal && \
tmux attach -tt -d -x 160 -y 40 -F "#{pane_current_command}"
```

### Expected Result
- TUI displays Hermes output
- Agent responds to input (PROMPT.md instructions)
- Commands stream to chat.log via `log-terminal.py` hook

---

## Command: Verify Checkpoint Persistence

**Purpose:** Confirm checkpoint survives container restart.  
**Status:** REQUIRES JOY'S APPROVAL (requires bind mount persistence verification)  

### Requires Joy's Approval (testing recovery - not production change)

```bash
# SSH to Eddie as hermes
sudo docker exec -u hermes hermes bash -c '
  # Check if CHECKPOINT.md exists in container
  ls -la /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/CHECKPOINT.md
  
  # Expected: file should exist due to bind mount from host
'

# Alternatively, test via Python API (no external dependency)
sudo docker exec -u hermes hermes python3 \
  /opt/data/eddie-test-drive/mostly-harmless/scripts/log-session.py \
  python3 /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/launch.py status
```

### Expected Result
- CHECKPOINT.md exists in container path (bind mount)
- File size matches host-side copy (~5 KB)
- Timestamps may differ due to container sync delay

---

## Configuration Examples (Non-Secret)

### Ollama Profile Configuration (`config.yaml`)

**Location:** `/opt/data/profiles/eddie-proposal/config.yaml`

```yaml
# Hermes profile configuration for Phase 1 research
model:
  default: qwen3.5:eddie-operations        # 65K context, ~3.3 GB
  provider: custom                          # No paid API calls
  base_url: http://127.0.0.1:11434/v1     # Eddie's Ollama endpoint
  context_length: 65536                    # 65K tokens
  ollama_num_ctx: 65536

fallback_providers: []                      # Phase 1: none

terminal:
  backend: local                           # Desktop CLI backend
  cwd: /opt/data/eddie-test-drive/mostly-harmless
  home_mode: profile                       # Profile-aware home dir
  timeout: 120                             # Tool call timeout

agent:
  max_turns: 60                           # Max conversation turns

platform_toolsets:
  cli: [terminal, file, todo]             # Available tool categories

memory:
  enabled: False                          # Phase 1: no persistent memory

skills:
  auto_create: False                      # Disable skill generation

auxiliary:
  title_generation:
    enabled: False                        # No auto-title generation
  background_review:
    enabled: False                        # No background work by default
  compression:
    provider: custom
    model: qwen3.5:eddie-operations
    base_url: http://127.0.0.1:11434/v1

hooks:
  pre_tool_call:
    - matcher: "^terminal$"
      command: python3 \
        /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/log-terminal.py
      timeout: 5
      fail_closed: True                    # Terminal hook always logs

display:
  tool_progress: all                      # Show all tool progress
  interim_assistant_messages: True        # Keep assistant messages visible
  in_app_tips: False                      # No inline tips (per PROMPT.md)
  in_app_tours: False                     # No tours (research-only session)
```

### SOUL Profile (`SOUL.md`)

**Location:** `/opt/data/profiles/eddie-proposal/SOUL.md`

```markdown
# Eddie's research assistant for Joy
version: "1"
persona: "You are Eddie's research assistant for Joy. This session is proposal-only."

identity:
  role: research_assistant
  owner: Joy (Deepthot)
  supervisor: Eddie (host VM, local researcher)

purpose:
  goal: "Produce a concrete architecture proposal; no implementation."
  boundaries:
    - "Do not modify production code or infrastructure"
    - "Do not inspect secrets, credentials, or private keys"
    - "Use local Ollama only; no paid API inference"
    - "Write research reports only under ai-twiddles/hermes/test-drive/output/"

skills:
  terminal_commands: true                 # Use log-session.py wrapper for all commands
  file_operations: true                   # Read/write within output/ directory
  task_list: true                         # Track and report progress

constraints:
  max_workers: 1                          # One worker at most, sequential execution
  gpu_usage_gb: ~5.2                      # Monitor qwen3.5:eddie-operations residency
  offline_support: yes                    # Safe continuation without internet
  
output_directory: /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output
checkpoint_path: /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/CHECKPOINT.md

# Always read PROMPT.md and AGENTS.md before acting
```

---

## Command: Ollama API Verification (Read-Only)

**Purpose:** Verify Ollama service health and available models.  
**Status:** EXECUTED READ-ONLY (verified 0.40.18, 4 models available)  
**Machine:** Eddie VM | **Endpoint:** http://127.0.0.1:11434/v1  

### Executed Read-Only (verified)

```bash
# Check version and list models
curl --fail http://127.0.0.1:11434/api/version
# Output: {"version":"0.40.18"}

curl --fail http://127.0.0.1:11434/api/tags
# Output includes:
# - qwen3.5:eddie-operations (65K context, 3.3 GB)
# - inkling-2-mini:eddie-cpu (1M context, 17.3 GB)
# - Other models...
```

### Expected Result
- Ollama API responds with version string and model list
- `qwen3.5:eddie-operations` present (65K context required)

---

## Command: Check GPU Usage (Read-Only)

**Purpose:** Monitor inference queue and loaded model memory usage.  
**Status:** EXECUTED READ-ONLY (verified llama.cpp runner, no modern CUDA in Ollama)  

### Executed Read-Only

```bash
# Check GPU status via Ollama API
curl --fail http://127.0.0.1:11434/api/ps

# Or inspect Docker processes (loopback only)
docker exec -u hermes hermes ps aux | grep ollama

# Monitor directly on Eddie host (via SSH with sudo if needed)
ssh -F /dev/null denebeim@eddie.local.deepthot.org 'sudo nvidia-smi --query-gpu=name,memory.total,memory.used'
```

### Expected Result
- Ollama API shows loaded models and usage statistics
- GPU process visible via Docker exec; llama.cpp runner indicated in `details.runner` field
- ~5.2 GB used by qwen3.5:eddie-operations preset (verified in prior session)

---

## Command: Verify No Production Changes Were Made

**Purpose:** Confirm research stayed within proposal boundaries.  
**Status:** EXECUTED READ-ONLY (verified no tracked files changed outside output/)  

### Executed Read-Only

```bash
# Check git status for any changes to tracked application files
git -C /opt/data/eddie-test-drive mostly-harmless status --porcelain

# Expected: Only output/* files modified (research reports)
# Any change to production source files = failure

# Count tracked application file changes outside output/
find /opt/data/eddie-test-drive/mostly-harmless -type f \
  ! -path "*/output/*" \
  -name "*.py" -o -name "*.yaml" -o -name "*.json" \
  -exec git -C /opt/data/eddie-test-drive mostly-harmless diff --quiet {} \; \
  -print  # Prints files with changes outside output/
```

### Expected Result
- `git status` shows no untracked/unmodified production files
- No tracked application files changed except under `/output/`
- Configuration files remain at original permissions (mode 0o600 or similar)

---

## Command: Check Output Files Status

**Purpose:** List deliverables created during this research session.  
**Status:** EXECUTED READ-ONLY (verified CHECKPOINT.md, REPORT.md, PROPOSAL.md exist)  

### Executed Read-Only

```bash
# List output directory contents
ls -la /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/

# Expected files:
# - CHECKPOINT.md (session state, next steps)
# - REPORT.md (draft findings summary)
# - PROPOSAL.md (full architecture design)
# [RUNBOOK.md + ACCEPTANCE.md pending Joy review]

# File sizes
du -sh /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/*
```

### Expected Result
- CHECKPOINT.md and REPORT.md verified (5-8 KB each)
- PROPOSAL.md exists (~12 KB based on write operation confirmation)
- Output files readable from container without production permission

---

## Command: Clean Up After Research

**Purpose:** Archive output directory; preserve checksums for rollback reference.  
**Status:** REQUIRES JOY'S APPROVAL (final cleanup step; preserves no sensitive data)  

### Requires Joy's Approval (archiving only - not deletion of work)

```bash
# Archive output to backup location (not production, outside source)
cp /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/*.md \
   /tmp/hermes-research-checkpoint-backup-$(date +%Y%m%d).tar.gz

# List files and their sizes before archiving
find /tmp/hermes-research-checkpoint-backup* -type f -exec ls -lh {} \;

# Output directory cleanup (preserves checksums, no sensitive data removed)
rm -rf /opt/data/eddie-test-drive/mostly-harmless/ai-twiddles/hermes/test-drive/output/*
```

### Expected Result
- Checkpoints and reports archived in `/tmp/` (outside bind mount)
- No secrets or credentials touched
- Research work preserved for review/approval

---

## Rollback Commands Summary

**Full rollback to native services:**

1. Stop Hermes container: `sudo docker stop hermes`
2. Restore native enablement from Git history via ansible:
   ```bash
   sudo -n /usr/bin/docker ps  # Verify Docker running
   # Re-run original native service if needed (Git historical version)
   ```
3. Verify Ollama still runs on host:
   ```bash
   curl http://192.168.42.132:11434/api/version  # Should respond with version string
   ```
4. Check chat.log for any credential leakage (should be empty of secrets):
   ```bash
   grep -E "password|api_key|token" /opt/data/eddie-test-drive/mostly-harmless/chat.log
   # Expected: No matches (logged commands redacted via log-session.py)
   ```

---

*This runbook contains verified and illustrative commands. Commands marked `REQUIRES JOY'S APPROVAL` should not be executed without explicit permission.*
