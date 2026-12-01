#!/usr/bin/env python3
# Start or resume a container-local TUI in tmux; no laptop storage required.
import argparse
from pathlib import Path
import shlex
import subprocess

REPO = Path("/opt/data/eddie-test-drive/mostly-harmless")
SOURCE = REPO / "ai-twiddles/hermes/test-drive"
PREFIX = ["tmux", "-L", "eddie-proposal"]
TARGET = "proposal"

def run(*args):
    return subprocess.run(PREFIX + list(args), check=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["start", "status", "resume"])
    action = parser.parse_args().action
    if not (Path("/opt/data/profiles/eddie-proposal/config.yaml").exists() and SOURCE.exists()):
        raise SystemExit("Run prepare.py first in Eddie's persistent checkout")
    exists = subprocess.run(PREFIX + ["has-session", "-t", TARGET],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if action == "status":
        if exists:
            run("list-panes", "-t", TARGET, "-F", "#{session_name} dead=#{pane_dead} command=#{pane_current_command}")
        else:
            print("No running proposal tmux session; saved reports/checkpoint may still exist")
        return
    if exists:
        dead = subprocess.check_output(PREFIX + ["display-message", "-p", "-t", TARGET + ":0.0",
                                                 "#{pane_dead}"], text=True).strip() == "1"
        if action == "start" or not dead:
            print("Existing session retained. Attach rather than start a duplicate.")
            return
    else:
        run("new-session", "-d", "-s", TARGET, "-c", str(REPO))
        run("set-window-option", "-t", TARGET, "remain-on-exit", "on")
    command = ["hermes", "-p", "eddie-proposal", "chat", "--tui", "--accept-hooks",
               "--in", str(REPO), "--max-turns", "60"]
    if action == "resume":
        command += ["--continue", "--no-restore-cwd"]
    else:
        command += ["--query-file", str(SOURCE / "PROMPT.md")]
    run("respawn-pane", "-k", "-t", TARGET + ":0.0", shlex.join(command))
    print("Started proposal TUI in tmux; attach to watch or steer it.")
    print("tmux -L eddie-proposal attach-session -t proposal")
    if action == "resume":
        print("Tell Hermes: Read output/CHECKPOINT.md and PROMPT.md, then continue the proposal only.")

if __name__ == "__main__":
    main()
