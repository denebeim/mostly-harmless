#!/usr/bin/env python3
"""Validate one Authentik release transition without changing the host."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping
from pathlib import Path

import yaml


def load_catalog(path: Path) -> dict[str, dict[str, object]]:
    """Load the one release catalog shared with Ansible."""
    defaults = yaml.safe_load(path.read_text(encoding="utf-8"))
    catalog = defaults["authentik_upgrade_catalog"]
    if not isinstance(catalog, Mapping):
        raise ValueError("Authentik release catalog must be a mapping")
    return dict(catalog)


def validate_transition(current: str, target: str, versions: tuple[str, ...]) -> str:
    """Return a status message if the requested transition is safe."""
    if current not in versions:
        raise ValueError(f"Unknown current Authentik release: {current}")
    if target not in versions:
        raise ValueError(f"Unsupported target Authentik release: {target}")
    distance = versions.index(target) - versions.index(current)
    if distance < 0:
        raise ValueError("Authentik downgrades are not supported")
    if distance > 1:
        raise ValueError("Only the same release or the immediately following release is allowed")
    return "same-version reconciliation" if distance == 0 else "next release transition"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("target")
    parser.add_argument(
        "--catalog",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "roles/authentik/defaults/main.yaml",
    )
    args = parser.parse_args()
    try:
        versions = tuple(load_catalog(args.catalog))
        status = validate_transition(args.current, args.target, versions)
    except (OSError, KeyError, ValueError, yaml.YAMLError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
