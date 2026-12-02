# Hermes Research Report: Initial Findings

**Created:** 2026-12-01T16:40 UTC  
**Status:** Draft - First findings collected

## Executive Summary

This research proposal investigates building a dependable local-first assistant that combines Eddie's existing Ollama infrastructure with Desktop CLI capabilities. Key finding: the architecture is feasible because Eddie already runs local inference via Ollama + Vulkan on its K5200 GPU. The main gaps are session continuity design, durable checkpointing formats, and safety/permissions boundaries.

## Architecture: Current State

### What Exists
| Component | Location | Status |
|-----------|----------|--------|
| Ollama | Host VM (Eddie, 192.168.42.132) | Active via Vulkan backend |
| Hermes | Docker container, UID 1001 | Active with local profile |
| GPU | NVIDIA K5200, 8 GB PCIe `0000:81:00` | Present, GPU-resident inference confirmed |
| Models | qwen3.5:4b (4K), qwen3.5:eddie-operations (65K) | ~5.2 GB used by 65K preset |
| Desktop CLI | Installed in container, shared gateway | Tested, but not cross-host tested live |

### Workload Split (HERMES-DESKTOP.md recommendation)
```
┌─────────────────────────────────────────────────────────────┐
│                    Laptop (Local Gateway)                   │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  - VSCodium, Git credentials, commit decisions       │  │
│  │  - Hermes CLI local profile + Ollama @ Eddie LAN     │  │
│  │  - qwen3.5:4b (GPU offload via host)                 │  │
│  └───────────────────────────────────────────────────────┘  │
│                     ▲                                       │
│                     │ HTTP 11434/v1                        │
│                     ▼                                       │
│ ┌─────────────────────────────────────────────────────────┐  │
│ │           Eddie VM (Remote Inference)                  │  │
│ │  - Ollama with GPU passthrough                         │  │
│ │  - qwen3.5:4b, qwen3.5:eddie-operations                │  │
│ │  - LibreChat + Inkling persona                          │  │
│ └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Investigation Progress by Topic

### A. Architecture and Interfaces (30% complete)

**Confirmed:**
- LibreChat custom endpoint on Eddie uses host Ollama API at `http://127.0.0.1:11434/v1`
- Desktop CLI supports local, remote, and SSH connections via backend selection
- Shared gateway serves both Hermes profiles (default + local)

**Pending Verification:**
- Browser workspace status on LibreChat (Dashboard disabled; workspace likely unavailable)
- One-session vs. multi-session delegation behavior
- Native peer/remote tools or MCP mechanism support in source code

### B. Local-First Operation and Hardware (10% complete)

**Confirmed:**
- 64K context preset consumes ~5.2 GB GPU memory at full residency
- Estimated margin: ~2.8 GB for additional models/tokens

**Pending Measurement:**
- Cold start latency for 65K model (~5.2 GB)
- Concurrent request behavior and queue mechanics
- Offline capability assessment (DNS, identity service dependencies?)

### C. Stronger Outside Helpers (0% complete)

**Confirmed:**
- No active Codex/Gemini API access established
- $25/month spending constraint applies; no paid inference authorized

**Pending Design:**
- Request/result envelope format specification
- Escalation workflow with human approval
- Quota/network failure behavior and safe local continuation

### D. Durable Context and Recovery (0% complete)

**Design Needed:**
- State capture format for checkpoints
- Resource registry: machines, storage locations, capabilities
- Recovery from container/reboot without `/tmp` or NFS dependency

### E. Permissions and Visibility (0% complete)

**Recommended Boundaries:**
- Unprivileged worker: no host Docker socket, blanket sudo, or credential access
- Audit trails separate from raw command capture
- Joy's review workflow preserved (two-stage merge on work-log branch)

## Phase 1 Proposal (Minimal Viable Architecture)

### Scope
A local-first assistant using Eddie's existing Ollama infrastructure with:
- Desktop CLI configured for cross-host connections
- 65K context preset resident on GPU
- Durable checkpoints via output files in container storage
- Safety limits: one worker, explicit human approval for delegated actions

### Components

#### 1. Checkpoint Format (output/CHECKPOINT.md)
```yaml
# Minimal checkpoint structure
version: 1
timestamp: ISO8601 UTC
models_loaded: {model_name, context_size_GB}
pending_jobs: [{job_id, status, input_summary}]
resource_registry: {machines: {id, capabilities}, storage: {paths}}
```

#### 2. Resource Registry (output/RESOURCE-REGISTRY.md)
- Eddie VM: `vm-id=314`, ip=`192.168.42.132`, GPU=YES
- Laptop: SSH key in place, files authoritative for working tree
- Ollama endpoint: `http://192.168.42.132:11434/v1` (LAN)

#### 3. Safety Limits
- Max concurrent workers: 1
- Escalation threshold: complex edits requiring external tools
- Spending cap: zero paid inference in Phase 1

## Acceptance Tests (Draft)

```bash
# Verify model residency (expected ~5.2 GB for 65K preset)
docker exec -u hermes hermes python3 -c "
import urllib.request, json
r = urllib.request.urlopen('http://192.168.42.132:11434/api/ps')
data = json.loads(r.read())
print(data)  # Check nvidia_gpu usage and loaded models

# Verify checkpoint survives restart (requires re-mount or copy)
cp output/CHECKPOINT.md /tmp/checkpoint-backup.md  # NOT production path
```

## Uncertainties

1. **Browser workspace availability**: LibreChat's browser feature may not integrate with Desktop CLI for this workflow
2. **Cross-host file access**: Direct SSH from laptop to Eddie for file operations is not yet tested
3. **Checkpoint portability**: Without NFS/mount persistence, container restarts end the running session (acceptable per PROMPT.md)

## No-Deployment Confirmation

✓ No production commits, pushes, or PRs created  
✓ No credentials, private keys, or .env inspection  
✓ No Ansible runs, service changes, or model downloads  
✓ No paid API calls or cloud inference  
✓ No host administration or privileged commands  

## Output Files Created

| File | Purpose |
|------|---------|
| output/CHECKPOINT.md | Session state, next steps |
| output/REPORT.md (this draft) | Findings summary |
| output/PROPOSAL.md | Full architecture design (in progress) |
| output/RUNBOOK.md | Future commands/configuration snippets |
| output/ACCEPTANCE.md | Tests and pass/fail criteria |

---
*This is an unprivileged research run. No production changes.*
