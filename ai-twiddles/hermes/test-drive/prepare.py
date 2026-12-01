#!/usr/bin/env python3
# Prepare only an isolated profile and research output directory inside Eddie.
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import urllib.request

REPO = Path("/opt/data/eddie-test-drive/mostly-harmless")
SOURCE = REPO / "ai-twiddles/hermes/test-drive"
PROFILE = Path("/opt/data/profiles/eddie-proposal")

def main():
    if os.getuid() != 1001 or not Path("/opt/hermes/run_agent.py").exists():
        raise SystemExit("Run only as hermes inside Eddie's existing Hermes container")
    if SOURCE.resolve() != Path(__file__).resolve().parent:
        raise SystemExit("Refusing a checkout outside Eddie's persistent test directory")
    if shutil.disk_usage(REPO).free < 1024**3:
        raise SystemExit("Less than 1 GiB free; stop and ask the operator")
    with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=15) as response:
        names = {entry["name"] for entry in json.load(response)["models"]}
    model = "qwen3.5:eddie-operations"
    if model not in names:
        raise SystemExit("Required local 64K model preset is absent; do not create it automatically")
    if not PROFILE.exists():
        subprocess.run(["hermes", "profile", "create", "eddie-proposal", "--no-alias"], check=True)
    backup = PROFILE / "backups" / ("test-drive-" + time.strftime("%Y%m%d-%H%M%S"))
    backup.mkdir(parents=True, mode=0o700, exist_ok=True)
    config = {
        "model": {"default": model, "provider": "custom", "base_url": "http://127.0.0.1:11434/v1",
                  "context_length": 65536, "ollama_num_ctx": 65536},
        "fallback_providers": [],
        "terminal": {"backend": "local", "cwd": str(REPO), "home_mode": "profile", "timeout": 120},
        "agent": {"max_turns": 60},
        "platform_toolsets": {"cli": ["terminal", "file", "todo"]},
        "memory": {"enabled": False},
        "skills": {"auto_create": False},
        "auxiliary": {
            "title_generation": {"enabled": False, "model_upgrade_enabled": False},
            "background_review": {"enabled": False},
            "compression": {"provider": "custom", "model": model, "base_url": "http://127.0.0.1:11434/v1"},
        },
        "hooks": {"pre_tool_call": [{
            "matcher": "^terminal$", "command": "python3 " + str(SOURCE / "log-terminal.py"),
            "timeout": 5, "fail_closed": True,
        }]},
        "display": {"tool_progress": "all", "interim_assistant_messages": True,
                    "in_app_tips": False, "in_app_tours": False},
    }
    soul = ("You are Eddie's research assistant for Joy. This session is proposal-only. "
            "Read and obey " + str(REPO / "ai-twiddles/hermes/AGENTS.md") + ". "
            "Never modify production, inspect secrets, install software, use paid models, or push. "
            "Use local Ollama only. Save useful checkpoints early and often. "
            "Write research reports only under ai-twiddles/hermes/test-drive/output/.\n")
    for name, content in [("config.yaml", json.dumps(config, indent=2) + "\n"), ("SOUL.md", soul)]:
        target = PROFILE / name
        if target.exists():
            shutil.copy2(target, backup / name)
        target.write_text(content)
        target.chmod(0o600)
    output = SOURCE / "output"
    output.mkdir(exist_ok=True)
    initial = output / "CHECKPOINT.md"
    if not initial.exists():
        initial.write_text("# Research checkpoint\n\nPrepared; agent has not started.\n"
                           "Read ../PROMPT.md and ../../AGENTS.md. First write REPORT.md, then investigate.\n")
    print("Prepared isolated eddie-proposal profile; agent not started")
    print("Reports:", output)
    print("No services, models, packages or shared profiles changed")

if __name__ == "__main__":
    main()
