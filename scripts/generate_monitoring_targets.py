#!/usr/bin/env python3
"""
Generate Prometheus file-based service discovery targets from canonical site hosts.csv.
Adheres to D016: derives targets without hardcoding IPs or topology in public playbooks.
"""

import csv
import json
import sys
from pathlib import Path

def generate_targets(hosts_csv_path: Path):
    if not hosts_csv_path.is_file():
        raise FileNotFoundError(f"Missing required host inventory: {hosts_csv_path}")

    node_targets = []
    cadvisor_targets = []

    with hosts_csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = (row.get("name") or "").strip()
            ip = (row.get("ip") or "").strip()
            zone_group = (row.get("zone_group") or "").strip()

            if not ip or not name:
                continue

            # Skip physical router or printer from standard VM/node exporter targets
            if name in ["router", "printer"]:
                continue

            node_targets.append({
                "targets": [f"{ip}:9100"],
                "labels": {
                    "instance": name,
                    "ip": ip,
                    "zone_group": zone_group,
                }
            })

            # Docker hosts get cAdvisor target on :8080
            # Common hosts known or tagged with docker in Deepthot:
            if name in ["services", "dmz", "mailcow", "eddie", "arr", "monitoring"]:
                cadvisor_targets.append({
                    "targets": [f"{ip}:8080"],
                    "labels": {
                        "instance": name,
                        "ip": ip,
                        "zone_group": zone_group,
                    }
                })

    return node_targets, cadvisor_targets

def main():
    if len(sys.argv) < 3:
        print("Usage: generate_monitoring_targets.py <hosts_csv> <output_dir>", file=sys.stderr)
        sys.exit(1)

    hosts_csv_path = Path(sys.argv[1])
    output_dir = Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)

    node_targets, cadvisor_targets = generate_targets(hosts_csv_path)

    (output_dir / "nodes.json").write_text(json.dumps(node_targets, indent=2) + "\n", encoding="utf-8")
    (output_dir / "cadvisor.json").write_text(json.dumps(cadvisor_targets, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
