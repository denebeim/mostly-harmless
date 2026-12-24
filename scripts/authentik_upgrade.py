#!/usr/bin/env python3
"""Validate one Authentik release transition without changing the host."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping
from pathlib import Path

import yaml


def parse_mount_inspection(output: str) -> dict[str, str]:
    """Parse Docker inspect lines formatted as container-destination=host-source."""
    mounts: dict[str, str] = {}
    for line in output.splitlines():
        if not line:
            continue
        destination, separator, source = line.partition("=")
        if not separator or not destination.startswith("/") or not source.startswith("/"):
            raise ValueError(f"Invalid Docker mount inspection line: {line!r}")
        if destination in mounts:
            raise ValueError(f"Duplicate Docker mount destination: {destination}")
        mounts[destination] = source
    return mounts


def validate_mounts(
    server_output: str,
    worker_output: str,
    *,
    stage: str,
    templates_source: str,
    certs_source: str,
    legacy_media_source: str,
    data_source: str,
    worker_enabled: bool = True,
) -> None:
    """Validate service-specific mount destinations and stage-specific data."""
    server = parse_mount_inspection(server_output)
    worker = parse_mount_inspection(worker_output) if worker_enabled else {}
    expected_data = ("/media", legacy_media_source) if stage == "legacy" else ("/data", data_source)
    destination, source = expected_data
    expected = {"/templates": templates_source, destination: source}
    for container_path, host_path in expected.items():
        if server.get(container_path) != host_path:
            raise ValueError(f"Server mount {container_path} does not match its configured source")
    if worker_enabled and worker.get("/certs") != certs_source:
        raise ValueError("Worker mount /certs does not match its configured source")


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
    parser.add_argument("current", nargs="?")
    parser.add_argument("target", nargs="?")
    parser.add_argument(
        "--catalog",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "roles/authentik/defaults/main.yaml",
    )
    parser.add_argument("--validate-mounts", action="store_true")
    parser.add_argument("--stage", choices=("legacy", "current"))
    parser.add_argument("--server-output", default="")
    parser.add_argument("--worker-output", default="")
    parser.add_argument("--templates-source", default="")
    parser.add_argument("--certs-source", default="")
    parser.add_argument("--legacy-media-source", default="")
    parser.add_argument("--data-source", default="")
    parser.add_argument("--worker-enabled", default="true")
    parser.add_argument("--inspect-mounts", action="store_true")
    args = parser.parse_args()
    try:
        if args.inspect_mounts:
            destinations = ["/templates"]
            destinations.append("/data" if args.stage == "current" else "/media")
            print("\n".join(destinations + (["/certs"] if args.worker_enabled.lower() == "true" else [])))
            return 0
        if args.validate_mounts:
            if args.stage is None:
                raise ValueError("--stage is required for mount validation")
            validate_mounts(
                args.server_output,
                args.worker_output,
                stage=args.stage,
                templates_source=args.templates_source,
                certs_source=args.certs_source,
                legacy_media_source=args.legacy_media_source,
                data_source=args.data_source,
                worker_enabled=args.worker_enabled.lower() == "true",
            )
            print("mounts validated")
            return 0
        if args.current is None or args.target is None:
            parser.error("current and target are required unless --validate-mounts is used")
        versions = tuple(load_catalog(args.catalog))
        status = validate_transition(args.current, args.target, versions)
    except (OSError, KeyError, ValueError, yaml.YAMLError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
