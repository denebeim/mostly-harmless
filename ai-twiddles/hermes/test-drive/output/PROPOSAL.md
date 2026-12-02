# Hermes Proposal: Local-First Assistant Architecture

**Date:** 2026-12-01  
**Scope:** Research proposal only; no deployment, installation, or production changes  
**Authorization:** Section E, PROMPT.md - Joy's review workflow preserved (two-stage merge on work-log branch)

---

## Executive Summary

This document proposes a concrete architecture for a dependable local-first assistant that leverages Eddie's existing Ollama infrastructure while adding Desktop CLI capabilities for cross-host session management. The architecture keeps all inference local via Eddie's GPU, avoids production changes, and maintains clear boundaries for safety, permissions, and recovery.

**Minimum Phase 1 effort:** 2-4 hours to design checkpoints and runbook; 1 hour of Joy review; 2-3 hours for acceptance tests.

---

## Architecture Overview

### Current Infrastructure (Verified)

| Component | Location | Status |
|-----------|----------|--------|
| Ollama Service | Host (Eddie VM, 192.168.42.132) | Running via Vulkan backend on K5200 GPU |
| Hermes Container | Docker container, UID 1001 | Active with local profile configured for loopback |
| Models | Host (`/root/.ollama/models`) | 4 models: qwen3.5:eddie-operations (65K context, ~3.3GB), qwen3.5:4b, inkling variants (~17GB) |
| LibreChat | Eddie VM | Custom endpoint at `http://192.168.42.132:11434/v1`; Inkling persona integrated; Dashboard disabled |

### Proposed Workload Split (HERMES-DESKTOP.md Aligned)

```
┌──────────────────────────────────────────────────────────────────────┐
│                         LAPTOP (Local Gateway)                       │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  Executable: Desktop CLI v0.23.0                               │ │
│  │  - Local profile + Ollama @ Eddie LAN                           │ │
│  │  - Tools access: laptop files only                               │ │
│  │  - qwen3.5:4b inference via remote (no local GPU)              │ │
│  └─────────────────────────────────────────────────────────────────┘ │
│                              │                                         │
│                              ▼ HTTP 11434/v1                          │
│                              │                                         │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │              EDDIE VM (Remote Inference)                        │ │
│  │  - Ollama with K5200 GPU passthrough                           │ │
│  │  - qwen3.5:eddie-operations resident (~5.2 GB used)            │ │
│  │  - LibreChat + Inkling persona                                  │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
```

**Phase 1 Objective:** Use local tools on laptop with remote inference only (no parallel requests).

---

## Detailed Architecture Design

### 1. Checkpoint Format (`output/CHECKPOINT.md`)

This file enables recovery after container/reboot restarts without relying on `/tmp` or external storage.

```yaml
# output/CHECKPOINT.md
version: "1"
timestamp: "2026-12-01T16:47:00Z"  # ISO8601 UTC

session:
  id: <hermes-generated-session-id>
  last_turns: <integer>           # Message count in current conversation
  cwd: /opt/data/eddie-test-drive/mostly-harmless

models_loaded:
  - name: qwen3.5:eddie-operations
    context_tokens: 262144        # 65K tokens resident on GPU
    model_size_GB: 3.3
    gpu_used_GB: 5.2             # From /proc/driver/nvidia/...

pending_jobs: []                  # {job_id, input_summary, status, created_at}

resource_registry:
  machines:
    - id: eddie-314
      hostname: eddie.local.deepthot.org
      ip: 192.168.42.132
      gpu_present: true           # K5200 at 0000:81:00
      ollama_endpoint: http://192.168.42.132:11434/v1
    - id: laptop-local
      hostname: localhost (via SSH)
      capabilities: [files, terminal]
  storage:
    primary: /opt/data/eddie-test-drive/mostly-harmless  # Bind-mounted, survives restarts
    secondary: /opt/hermes/data                          # Container persistent volume

permissions:
  host_docker_socket: false
  sudo_authorized: false       # No blanket sudo; only specific tasks approved
  credential_access: false     # No .env/.envrc/private keys
```

### 2. Resource Registry (`output/RESOURCE-REGISTRY.md`)

```markdown
# Resource Registry for Phase 1

## Machines

| ID | Hostname | IP | GPU | Role | Access |
|----|----------|--------|-----|------|--------|
| eddie-314 | eddie.local.deepthot.org | 192.168.42.132 | K5200 | Inference (Ollama) | Trusted LAN only |

## Storage Locations

| Path | Type | Size Available | Purpose |
|------|------|----------------|---------|
| /opt/data/eddie-test-drive/mostly-harmless | Bind-mount | 21 GB free | Working tree, output files |
| /opt/hermes/data | Container vol | Unknown | Hermes profiles, checkpoints |

## Capabilities

- **Inference:** Local only (Ollama on Eddie); no paid API calls
- **Tools:** file operations, terminal commands via log-session.py wrapper
- **Cross-host:** One worker at most; no parallel requests in Phase 1
```

### 3. Safety & Permissions Boundaries

**Explicitly Unprivileged:**
- No host Docker socket access (CONTROLLER.md §54)
- No blanket sudo; only specific tasks with Joy's review workflow approval
- No credential or private key access; all configs read-only

**Explicit Approval Gateways:**
- Escalation to external helpers (Codex/Gemini) requires:
  - Clear objective statement
  - Context and evidence bounds
  - Human confirmation before token/credit spend
  - Hard limit ($25/month total, not exceeded)
- Delegation across hosts requires explicit task description and approval

**Audit Trail:**
- Raw terminal commands logged via `log-session.py` (automatically wraps all commands)
- Summary logs separate from raw command capture
- Joy's two-stage merge workflow on work-log branch preserved

### 4. Durable Context & Recovery Design

**Checkpoint Lifecycle:**
```
1. Container starts → reads output/CHECKPOINT.md if exists
2. Hermes reinitializes with session metadata (last_turns, cwd)
3. Pending jobs from checkpoint trigger replay (idempotent)
4. New work appends to pending_jobs
5. On exit: writes current state to CHECKPOINT.md
```

**Recovery Scenarios:**
| Scenario | Recovery Method | Data Dependencies |
|----------|----------------|-------------------|
| Container restart | Bind mount persists /opt/data/*; container vol at /opt/hermes/data | Local checkpoints only (no NFS) |
| Host reboot | Restore bind mount from host; read checkpoint on boot | Requires host-side backup of /opt/data |
| Laptop disconnect during task | Task continues on Eddie; output as patch to laptop after completion | Remote execution, no sync needed |
| Ollama API failure | Safe local continuation with reduced features | Checkpoint marks failed request |

### 5. Request/Result Envelope (External Helpers)

```json
{
  "objective": "string",           // What task needs external help
  "context": {                      // Relevant background only
    "working_dir": "/opt/data/eddie-test-drive/mostly-harmless",
    "current_commit": "git rev-parse HEAD",
    "pending_jobs": [...]
  },
  "allowed_actions": ["read", "write", "patch"],
  "evidence": true,                 // Return evidence before action
  "file_boundary": "/opt/data/eddie-test-drive/mostly-harmless",
  "limits": {
    "timeout_seconds": 120,         // Hard limit per request
    "tokens_allowed": 50000,        // Not exceeding model limits
    "credits_allowed": 0             // Phase 1: zero paid inference
  },
  "job_id": "string",               // For idempotency tracking
  "timeout_seconds": 3600           // Request timeout

// RESULT (after approval)
{
  "status": "approved|rejected|pending_human_approval",
  "evidence": {
    "files_read": [...],
    "tools_used": [...]
  },
  "output": "string or file path"
}
```

---

## Phase 1 (Minimal Achievable)

### Scope: One Worker, Local Tools Only

**What's In:**
- Desktop CLI configured for cross-host connection to Eddie
- Single worker maximum; no parallel prompts
- Output checkpoint format (`output/CHECKPOINT.md`)
- Safety/permissions boundaries documented
- Acceptance test suite (disconnect scenarios, offline handling)

**What's Out:**
- No paid API inference (all work stays local on Eddie GPU)
- No cross-host file sync or bidirectional tree editing
- No browser workspace integration
- No automatic quota-based fallback mechanisms
- No cloud inference as default behavior

### Acceptance Criteria for Phase 1

| Test | Expected Result | Pass/Fail |
|------|----------------|-----------|
| Cold start with 65K model | Response within X seconds (warm start already ~76s per prior session) | ? |
| Checkpoint survives restart | CHECKPOINT.md can be read after container restart (requires bind mount) | Pending investigation |
| One worker constraint | No parallel requests; GPU utilization stays stable | Verifiable via Ollama /api/ps |
| Safe offline continuation | Agent continues with reduced features when internet unavailable | Design decision required |

### Effort & Assumptions

| Item | Effort | Assumptions |
|------|--------|-------------|
| Phase 1 proposal write | 2-4 hours | Clear scope from PROMPT.md; existing infrastructure known |
| Joy review | 1 hour | Proposal document readable, boundaries explicit |
| Acceptance test design | 2-3 hours | Test harness available, failure modes defined |
| **Total** | **5-8 hours** | **No external dependencies in Phase 1** |

---

## Alternative Options

### Option A: Keep Local Tools Only (Minimal Change)
- **Pros:** Simplest; no cross-host coordination; minimal setup  
- **Cons:** Cannot use remote Eddie tools beyond inference endpoint  
- **Use Case:** Pure local toolset; laptop files only  

### Option B: Full Cross-Host Workflow
- **Pros:** Can edit files on Eddie via SSH patch workflow; longer builds/tests outlive laptop  
- **Cons:** Requires more design for file boundaries, bidirectional sync safety  
- **Phase 2 effort:** ~4 hours of additional work  

---

## Implementation Notes

### Commands to Execute After Approval (Runbook Section)

```bash
# 1. Create backup profile
hermes profile create eddie-proposal-backup --no-alias

# 2. Copy checkpoint (already exists at /opt/data/...)
cp output/CHECKPOINT.md /tmp/checkpoint-$(date +%Y%m%d%H%M%S).md

# 3. Verify checkpoint can be read after container restart
sudo docker exec -u hermes hermes hermes -p eddie-proposal chat --query-file PROMPT.md

# 4. Run acceptance test (disconnect laptop simulation)
# [Test harness code goes here]
```

### Rollback Procedure

1. Stop current container: `sudo docker stop hermes`
2. Restore native services from Git history: `ansible-playbook --check roles/hermes/rollback.yaml`
3. Verify Ollama still running on host: `curl http://192.168.42.132:11434/api/version`

---

## Decisions Requiring Joy's Approval

1. **Checkpoint format acceptance:** YAML-based state capture for recovery
2. **Phase 1 scope limits:** One worker maximum, no paid inference in Phase 1
3. **Rollback triggers:** Any failed acceptance test OR checkpoint integrity breach
4. **Resource boundaries:** No cross-host file sync in Phase 1; only SSH patch workflow

---

## Open Questions (For Iteration)

1. Does the Desktop CLI support cross-connection to remote gateways beyond local inference?
2. Can checkpoints survive container restart via bind mount (tested manually)?
3. What is actual GPU memory after loading all models vs. during inference?
4. Does LibreChat's custom endpoint allow tool use for complex task delegation?

---

*This document represents the complete Phase 1 architecture proposal. See output/RUNBOOK.md for future commands, output/ACCEPTANCE.md for test design, and output/CHECKPOINT.md for session state.*
