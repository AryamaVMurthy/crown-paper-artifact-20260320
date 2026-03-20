#!/usr/bin/env python3
"""Build a retained scheduler ablation report from repeated stream holdouts."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _policy_mean(policy: dict[str, Any]) -> float:
    total = policy.get("total_latency_ms")
    if not isinstance(total, dict):
        raise ValueError("policy.total_latency_ms must be an object")
    return float(total["mean"])


def _extract_rows(*, scenario_id: str, holdout_report: dict[str, Any]) -> list[dict[str, object]]:
    policies = holdout_report.get("policies")
    if not isinstance(policies, list) or not policies:
        raise ValueError("holdout_report.policies must be a non-empty list")
    baseline = None
    for policy in policies:
        if policy.get("policy_id") == "scheduler_support_cache_aware":
            baseline = policy
            break
    if baseline is None:
        raise ValueError(f"{scenario_id}: scheduler_support_cache_aware policy is required")
    baseline_mean = _policy_mean(baseline)
    rows: list[dict[str, object]] = []
    for policy in policies:
        mean_latency = _policy_mean(policy)
        speedup_vs_policy = mean_latency / baseline_mean if policy.get("policy_id") == "scheduler_support_cache_aware" else baseline_mean / mean_latency
        rows.append(
            {
                "scenario_id": scenario_id,
                "policy_id": str(policy["policy_id"]),
                "repeat_count": int(policy["repeat_count"]),
                "pass_rate": float(policy["pass_rate"]),
                "all_step_manifests_stable": all(bool(step["stable_selected_manifest"]) for step in policy.get("steps", [])),
                "mean_total_latency_ms": mean_latency,
                "latency_spread_ms": float(policy["total_latency_ms"]["max"]) - float(policy["total_latency_ms"]["min"]),
                "speedup_vs_cache_aware": speedup_vs_policy,
            }
        )
    return rows


def build_report(
    *,
    default_holdout_report: dict[str, Any],
    voice_holdout_report: dict[str, Any],
) -> dict[str, object]:
    rows = _extract_rows(scenario_id="mixed_default", holdout_report=default_holdout_report)
    rows.extend(_extract_rows(scenario_id="voice_repeat_hot", holdout_report=voice_holdout_report))
    summary_by_scenario: list[dict[str, object]] = []
    for scenario_id in sorted({str(row["scenario_id"]) for row in rows}):
        scenario_rows = [row for row in rows if row["scenario_id"] == scenario_id]
        best = min(scenario_rows, key=lambda row: float(row["mean_total_latency_ms"]))
        summary_by_scenario.append(
            {
                "scenario_id": scenario_id,
                "winning_policy_id": best["policy_id"],
                "winning_mean_latency_ms": best["mean_total_latency_ms"],
                "policy_count": len(scenario_rows),
            }
        )
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "scenario_count": len(summary_by_scenario),
            "summary_by_scenario": summary_by_scenario,
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = [
        "scenario_id",
        "policy_id",
        "repeat_count",
        "pass_rate",
        "all_step_manifests_stable",
        "mean_total_latency_ms",
        "latency_spread_ms",
        "speedup_vs_cache_aware",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({name: row[name] for name in fieldnames})
    lines = [
        "# Scheduler Ablation Report",
        "",
        f"- scenarios: `{report['summary']['scenario_count']}`",
        "",
        "| scenario_id | policy_id | repeat_count | pass_rate | all_step_manifests_stable | mean_total_latency_ms | latency_spread_ms | speedup_vs_cache_aware |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['scenario_id']} | {row['policy_id']} | {row['repeat_count']} | {row['pass_rate']} | "
            f"{row['all_step_manifests_stable']} | {row['mean_total_latency_ms']} | {row['latency_spread_ms']} | {row['speedup_vs_cache_aware']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    default_holdout_report = _load_json(
        REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_default_warmset_budgeted_holdout_20260317" / "holdout_report.json"
    )
    voice_holdout_report = _load_json(
        REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_voice_repeat_hot_warmset_budgeted_holdout_20260317" / "holdout_report.json"
    )
    report = build_report(
        default_holdout_report=default_holdout_report,
        voice_holdout_report=voice_holdout_report,
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
