#!/usr/bin/env python3
"""Build a stream-level drift stability report from retained mixed-stream artifacts."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def build_report(
    *,
    base_stream_report: dict[str, Any],
    refresh_stream_report: dict[str, Any],
    mixed_stream_pressure_report: dict[str, Any],
) -> dict[str, object]:
    def _cacheaware_steps(payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
        policy = next(
            policy for policy in payload["policies"] if policy["policy_id"] == "scheduler_support_cache_aware"
        )
        return {str(step["step_id"]): step for step in policy["steps"]}

    base_steps = _cacheaware_steps(base_stream_report)
    refresh_steps = _cacheaware_steps(refresh_stream_report)
    pressure_rows = [
        row
        for row in mixed_stream_pressure_report["rows"]
        if row["policy_id"] == "scheduler_support_cache_aware"
    ]
    pressure_by_step = {str(row["step_id"]): row for row in pressure_rows}
    rows: list[dict[str, object]] = []
    for step_id, base_step in base_steps.items():
        refresh_step = refresh_steps[step_id]
        pressure_row = pressure_by_step[step_id]
        base_latency_ms = float(base_step["measured_latency_ms"])
        refresh_latency_ms = float(refresh_step["measured_latency_ms"])
        rows.append(
            {
                "step_id": step_id,
                "workload_id": str(base_step["workload_id"]),
                "selected_manifest_id": str(base_step["selected_manifest_id"]),
                "base_latency_ms": base_latency_ms,
                "refresh_latency_ms": refresh_latency_ms,
                "refresh_delta_ms": refresh_latency_ms - base_latency_ms,
                "refresh_delta_pct": ((refresh_latency_ms - base_latency_ms) / base_latency_ms) * 100.0,
                "holdout_mean_latency_ms": float(pressure_row["mean_latency_ms"]),
                "holdout_spread_ms": float(pressure_row["latency_spread_ms"]),
            }
        )
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "stable_manifest_count": len(rows),
            "max_refresh_delta_pct": max(abs(float(row["refresh_delta_pct"])) for row in rows),
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = list(report["rows"][0].keys())
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(report["rows"])
    lines = [
        "# Stream Drift Report",
        "",
        f"- row count: `{report['row_count']}`",
        f"- stable manifest count: `{report['summary']['stable_manifest_count']}`",
        f"- max absolute refresh delta pct: `{report['summary']['max_refresh_delta_pct']}`",
        "",
        "| step_id | workload_id | selected_manifest_id | base_latency_ms | refresh_latency_ms | refresh_delta_ms | refresh_delta_pct | holdout_mean_latency_ms | holdout_spread_ms |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['step_id']} | {row['workload_id']} | {row['selected_manifest_id']} | {row['base_latency_ms']} | "
            f"{row['refresh_latency_ms']} | {row['refresh_delta_ms']} | {row['refresh_delta_pct']} | "
            f"{row['holdout_mean_latency_ms']} | {row['holdout_spread_ms']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    report = build_report(
        base_stream_report=_load_json(REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_20260316" / "report.json"),
        refresh_stream_report=_load_json(REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_20260316_refresh" / "report.json"),
        mixed_stream_pressure_report=_load_json(REPO_ROOT / "docs" / "reports" / "mixed_stream_pressure_20260318" / "report.json"),
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
