#!/usr/bin/env python3
import json
import shlex
import sys

LOGGER = "/opt/data/eddie-test-drive/mostly-harmless/scripts/log-session.py"

def rewrite(payload):
    args = dict(payload.get("tool_input") or {})
    command = args.get("command")
    if payload.get("tool_name") != "terminal" or not isinstance(command, str):
        return {}
    try:
        tokens = shlex.split(command)
    except ValueError:
        tokens = []
    if tokens[:2] == ["python3", LOGGER]:
        if command.strip() == shlex.join(tokens):
            return {}
        return {"action": "block", "message": (
            "This command already invokes the logger but is not canonical. "
            "Send the plain command instead; the terminal hook wraps it automatically."
        )}
    args["command"] = shlex.join(["python3", LOGGER, "bash", "-o", "pipefail", "-c", command])
    return {"action": "modify", "args": args}

if __name__ == "__main__":
    print(json.dumps(rewrite(json.load(sys.stdin))))
