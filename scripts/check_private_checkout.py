#!/usr/bin/env python3
"""Verify that the private checkout matches the committed parent gitlink.

Checks Git state only. Does not establish validity of site configuration or
authorize provisioning. Never prints configuration contents.
"""
import argparse
import subprocess
from pathlib import Path


class CheckoutError(RuntimeError):
    pass


def git(root, *args):
    p = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                       text=True, check=False)
    if p.returncode:
        raise CheckoutError("Git check failed: " + args[0])
    return p.stdout.rstrip("\n")


def check(root):
    root = Path(root).resolve()
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise CheckoutError("Expected the parent repository root")
    entry = git(root, "ls-tree", "HEAD", "--", "pii").split()
    if len(entry) != 4 or entry[0:2] != ["160000", "commit"] or entry[3] != "pii":
        raise CheckoutError("No committed pii submodule pin")
    sub = root / "pii"
    if not sub.is_dir() or sub.is_symlink():
        raise CheckoutError("Private submodule is missing or not a directory")
    if Path(git(sub, "rev-parse", "--show-toplevel")).resolve() != sub.resolve():
        raise CheckoutError("Private submodule is not initialized")
    if git(sub, "rev-parse", "HEAD") != entry[2]:
        raise CheckoutError("Private submodule differs from parent commit")
    if git(sub, "status", "--porcelain", "--untracked-files=all"):
        raise CheckoutError("Private submodule contains uncommitted changes")
    if git(root, "status", "--porcelain", "--ignore-submodules=none", "--", "pii", ".gitmodules"):
        raise CheckoutError("Parent submodule mapping or pin has uncommitted changes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        check(args.root)
    except (CheckoutError, OSError) as exc:
        parser.exit(1, f"private checkout check failed: {exc}\n")
    print("Private checkout matches committed parent revision (Git state only).")


if __name__ == "__main__":
    main()
