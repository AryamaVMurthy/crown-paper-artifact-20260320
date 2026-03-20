#!/usr/bin/env python3
"""Build a retained mixed-stream pressure stability report."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def build_report(*, holdout_report: dict[str, Any]) -> dict[str, object]:
    policies = holdout_report.get("policies")
    if not isinstance(policies, list) or not policies:
        raise ValueError("holdout_report.policies must be a non-empty list")
    rows: list[dict[str, object]] = []
    summary_by_policy: list[dict[str, object]] = []
    stable_reference_steps: list[dict[str, object]] = []
    for policy in policies:
        steps = policy.get("steps")
        total_latency_ms = policy.get("total_latency_ms")
        if not isinstance(steps, list) or not isinstance(total_latency_ms, dict):
            raise ValueError("policy must contain steps list and total_latency_ms dict")
        policy_id = str(policy["policy_id"])
        pass_rate = float(policy["pass_rate"])
        total_mean = float(total_latency_ms["mean"])
        for step in steps:
            manifest_ids = step.get("selected_manifest_ids")
            measured_latency_ms = step.get("measured_latency_ms")
            if (
                not isinstance(manifest_ids, list)
                or not manifest_ids
                or not isinstance(measured_latency_ms, dict)
            ):
                raise ValueError("step must contain selected_manifest_ids and measured_latency_ms")
            row = {
                "policy_id": policy_id,
                "workload_id": str(step["workload_id"]),
                "step_id": str(step["step_id"]),
                "selected_manifest_id": str(manifest_ids[0]),
                "stable_selected_manifest": bool(step["stable_selected_manifest"]),
                "repeat_count": int(step["repeat_count"]),
                "mean_latency_ms": float(measured_latency_ms["mean"]),
                "min_latency_ms": float(measured_latency_ms["min"]),
                "max_latency_ms": float(measured_latency_ms["max"]),
                "latency_spread_ms": float(measured_latency_ms["max"]) - float(measured_latency_ms["min"]),
            }
            rows.append(row)
            if policy_id == "scheduler_support_cache_aware":
                stable_reference_steps.append(row)
        summary_by_policy.append(
            {
                "policy_id": policy_id,
                "pass_rate": pass_rate,
                "all_step_manifests_stable": all(bool(step["stable_selected_manifest"]) for step in steps),
                "total_mean_latency_ms": total_mean,
                "total_latency_spread_ms": float(total_latency_ms["max"]) - float(total_latency_ms["min"]),
            }
        )
    if not stable_reference_steps:
        raise ValueError("scheduler_support_cache_aware policy not found in holdout report")
    summary_by_policy.sort(key=lambda row: row["total_mean_latency_ms"])
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "policy_count": len(summary_by_policy),
            "repeat_count": int(holdout_report["repeat_count"]),
            "reference_policy": "scheduler_support_cache_aware",
            "reference_step_count": len(stable_reference_steps),
            "reference_steps_all_stable": all(bool(row["stable_selected_manifest"]) for row in stable_reference_steps),
            "summary_by_policy": summary_by_policy,
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = [
        "policy_id",
        "workload_id",
        "step_id",
        "selected_manifest_id",
        "stable_selected_manifest",
        "repeat_count",
        "mean_latency_ms",
        "min_latency_ms",
        "max_latency_ms",
        "latency_spread_ms",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({name: row[name] for name in fieldnames})
    lines = [
        "# Mixed Stream Pressure Report",
        "",
        f"- repeat count: `{report['summary']['repeat_count']}`",
        f"- reference policy: `{report['summary']['reference_policy']}`",
        f"- reference steps all stable: `{report['summary']['reference_steps_all_stable']}`",
        "",
        "## Policy summary",
        "",
        "| policy_id | pass_rate | all_step_manifests_stable | total_mean_latency_ms | total_latency_spread_ms |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in report["summary"]["summary_by_policy"]:
        lines.append(
            f"| {row['policy_id']} | {row['pass_rate']} | {row['all_step_manifests_stable']} | "
            f"{row['total_mean_latency_ms']} | {row['total_latency_spread_ms']} |"
        )
    lines.extend(
        [
            "",
            "## Reference policy steps",
            "",
            "| workload_id | step_id | selected_manifest_id | repeat_count | mean_latency_ms | latency_spread_ms |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in report["rows"]:
        if row["policy_id"] != report["summary"]["reference_policy"]:
            continue
        lines.append(
            f"| {row['workload_id']} | {row['step_id']} | {row['selected_manifest_id']} | {row['repeat_count']} | "
            f"{row['mean_latency_ms']} | {row['latency_spread_ms']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    holdout_report = _load_json(
        REPO_ROOT
        / "docs"
        / "reports"
        / "live_scheduler_streams_default_warmset_budgeted_holdout_20260317"
        / "holdout_report.json"
    )
    report = build_report(holdout_report=holdout_report)
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
