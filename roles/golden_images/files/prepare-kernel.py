#!/usr/bin/python3
"""Provide an unprivileged appliance with the installed kernel and matching modules."""
from pathlib import Path
import os
import shutil

source = Path("/boot/vmlinuz").resolve(strict=True)
if not source.name.startswith("vmlinuz-"):
    raise SystemExit("Unexpected worker kernel filename")
version = source.name.removeprefix("vmlinuz-")
if not (Path("/lib/modules") / version).is_dir():
    raise SystemExit("Kernel modules are not installed")
directory = Path("/var/cache/deepthot-image-kernel")
directory.mkdir(mode=0o755, exist_ok=True)
temporary = directory / "vmlinuz.next"
shutil.copyfile(source, temporary)
temporary.chmod(0o644)
os.replace(temporary, directory / "vmlinuz")
(directory / "version").write_text(version + "\n")
(directory / "version").chmod(0o644)
