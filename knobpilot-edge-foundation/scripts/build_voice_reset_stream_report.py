#!/usr/bin/env python3
"""Build a retained voice reset-stream stability report."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def build_report(*, stream_report: dict[str, Any]) -> dict[str, object]:
    policies = stream_report.get("policies")
    if not isinstance(policies, list) or not policies:
        raise ValueError("stream_report.policies must be a non-empty list")
    rows: list[dict[str, object]] = []
    manifest_ids: set[str] = set()
    latencies: list[float] = []
    regrets: list[float] = []
    for policy in policies:
        if policy.get("status") != "pass":
            continue
        for step in policy.get("steps", []):
            if step.get("workload_id") != "voice_assistant":
                continue
            if "reset" not in str(step.get("step_id", "")):
                continue
            if step.get("status") != "pass":
                continue
            manifest_id = str(step["selected_manifest_id"])
            manifest_ids.add(manifest_id)
            latency_ms = float(step["measured_latency_ms"])
            regret_ms = float(step.get("regret_ms") or 0.0)
            latencies.append(latency_ms)
            regrets.append(regret_ms)
            rows.append(
                {
                    "policy_id": str(policy["policy_id"]),
                    "step_id": str(step["step_id"]),
                    "selected_manifest_id": manifest_id,
                    "measured_latency_ms": latency_ms,
                    "regret_ms": regret_ms,
                }
            )
    if not rows:
        raise ValueError("No passing voice reset steps found")
    stable_manifest_id = next(iter(manifest_ids)) if len(manifest_ids) == 1 else ""
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "reset_step_count": len(rows),
            "stable_manifest_id": stable_manifest_id,
            "all_reset_regret_zero": all(value == 0.0 for value in regrets),
            "mean_reset_latency_ms": mean(latencies),
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = list(report["rows"][0].keys()) if report["rows"] else [
        "policy_id",
        "step_id",
        "selected_manifest_id",
        "measured_latency_ms",
        "regret_ms",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        if report["rows"]:
            writer.writerows(report["rows"])
    lines = [
        "# Voice Reset Stream Report",
        "",
        f"- reset step count: `{report['summary']['reset_step_count']}`",
        f"- stable manifest: `{report['summary']['stable_manifest_id']}`",
        f"- all reset regret zero: `{report['summary']['all_reset_regret_zero']}`",
        f"- mean reset latency ms: `{report['summary']['mean_reset_latency_ms']}`",
        "",
    ]
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    stream_report = _load_json(REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_voice_reset_cold_20260316" / "report.json")
    report = build_report(stream_report=stream_report)
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
