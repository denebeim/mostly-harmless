#!/usr/bin/env python3
from pathlib import Path
import json
import shutil
import subprocess
import time
import argparse
import urllib.request

SOURCE = Path(__file__).resolve().parent
PROFILE = Path.home() / ".hermes/profiles/eddie"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare-model", action="store_true")
    parser.add_argument("--select-local", action="store_true")
    args = parser.parse_args()
    if args.prepare_model:
        request = urllib.request.Request(
            "http://192.168.42.132:11434/api/create",
            data=(SOURCE / "model.json").read_bytes(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.load(response)
        if result.get("status") != "success":
            raise RuntimeError("Local model preparation did not succeed")
        print("Prepared separate 64K operations model")

    if not PROFILE.exists():
        subprocess.run(["hermes", "profile", "create", "eddie", "--no-alias"], check=True)
    backup = PROFILE / "backups" / ("operations-" + time.strftime("%Y%m%d-%H%M%S"))
    backup.mkdir(parents=True, mode=0o700, exist_ok=True)
    config = json.loads((SOURCE / "config.json").read_text())
    config["hooks"]["pre_tool_call"][0]["command"] = "python3 " + str(PROFILE / "log-terminal.py")
    for name, content in {
        "config.yaml": json.dumps(config, indent=2) + "\n",
        "SOUL.md": (SOURCE / "SOUL.md").read_text(),
        "log-terminal.py": (SOURCE / "log-terminal.py").read_text(),
    }.items():
        target = PROFILE / name
        if target.exists():
            shutil.copy2(target, backup / name)
        target.write_text(content)
        target.chmod(0o600)
    if args.select_local:
        desktop_root = Path.home() / ".config/Hermes"
        for name in ["connection.json", "connections.json"]:
            target = desktop_root / name
            if not target.exists():
                continue
            shutil.copy2(target, backup / ("desktop-" + name))
            settings = json.loads(target.read_text())
            if name == "connection.json":
                settings["mode"] = "local"
            else:
                settings["primary"] = "local"
                settings["lastUsed"] = "local"
            target.write_text(json.dumps(settings, indent=2) + "\n")
            target.chmod(0o600)
        shared = Path.home() / ".hermes/gateway-connections.json"
        if shared.exists():
            shutil.copy2(shared, backup / "gateway-connections.json")
            registry = json.loads(shared.read_text())
            registry["primary"] = "local"
            registry["lastUsed"] = "local"
            shared.write_text(json.dumps(registry, indent=2) + "\n")
            shared.chmod(0o600)
    launcher = Path.home() / ".local/bin/eddie-operations"
    launcher.parent.mkdir(parents=True, exist_ok=True)
    launcher.write_text(
        "#!/bin/sh\n"
        "cd /home/denebeim/projects/mostly-harmless || exit\n"
        "exec python3 /home/denebeim/projects/mostly-harmless/scripts/log-session.py "
        "/home/denebeim/.local/bin/hermes -p eddie --accept-hooks desktop --skip-build --cwd /home/denebeim/projects/mostly-harmless \"$@\"\n"
    )
    launcher.chmod(0o700)
    desktop = Path.home() / ".local/share/applications/eddie-operations.desktop"
    desktop.parent.mkdir(parents=True, exist_ok=True)
    desktop.write_text(
        "[Desktop Entry]\nType=Application\nName=Eddie Operations\n"
        "Comment=Chat with Eddie and delegate local system work\n"
        "Exec=" + str(launcher) + "\nIcon=hermes\nTerminal=false\nCategories=Utility;\n"
    )
    desktop.chmod(0o600)
    print("Installed Eddie Operations launcher")
    print("Installed Eddie profile; previous files are in", backup)
    print("Start with: hermes -p eddie --accept-hooks desktop --skip-build")

if __name__ == "__main__":
    main()
