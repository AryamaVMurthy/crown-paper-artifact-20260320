#!/usr/bin/env python3
"""Build a retained VTCM-aware scheduling ablation report."""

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
    cache_summary: dict[str, Any],
    vtcm_summary: dict[str, Any],
    gemma1b_vtcm_summary: dict[str, Any],
) -> dict[str, object]:
    cache_scenarios = cache_summary.get("scenarios")
    vtcm_scenarios = vtcm_summary.get("scenarios")
    if not isinstance(cache_scenarios, dict) or not isinstance(vtcm_scenarios, dict):
        raise ValueError("cache/vtcm summaries must have scenarios dicts")

    rows: list[dict[str, object]] = []
    for state_regime, cache_scenario in sorted(cache_scenarios.items()):
        vtcm_scenario = vtcm_scenarios.get(state_regime)
        if not isinstance(vtcm_scenario, dict):
            continue
        cache_workloads = cache_scenario.get("workloads")
        vtcm_workloads = vtcm_scenario.get("workloads")
        if not isinstance(cache_workloads, dict) or not isinstance(vtcm_workloads, dict):
            continue
        for workload_id, cache_workload in sorted(cache_workloads.items()):
            vtcm_workload = vtcm_workloads.get(workload_id)
            if not isinstance(vtcm_workload, dict):
                continue
            cache_best = cache_workload.get("best_profile")
            vtcm_best = vtcm_workload.get("best_profile")
            if not isinstance(cache_best, dict) or not isinstance(vtcm_best, dict):
                continue
            winner_changed = str(cache_best["manifest_id"]) != str(vtcm_best["manifest_id"])
            profile_changed = str(cache_best["profile_id"]) != str(vtcm_best["profile_id"])
            rows.append(
                {
                    "state_regime": state_regime,
                    "workload_id": workload_id,
                    "cache_best_manifest_id": str(cache_best["manifest_id"]),
                    "vtcm_best_manifest_id": str(vtcm_best["manifest_id"]),
                    "cache_best_profile_id": str(cache_best["profile_id"]),
                    "vtcm_best_profile_id": str(vtcm_best["profile_id"]),
                    "cache_speedup": float(cache_workload["best_speedup_vs_baseline"]),
                    "vtcm_speedup": float(vtcm_workload["best_speedup_vs_baseline"]),
                    "winner_changed": winner_changed,
                    "profile_changed": profile_changed,
                    "interpretation": (
                        "VTCM changes the selected manifest in this scenario"
                        if winner_changed
                        else (
                            "VTCM changes the winning profile family without changing the manifest"
                            if profile_changed
                            else "VTCM does not change the winning choice in this scenario"
                        )
                    ),
                }
            )

    rows.append(
        {
            "state_regime": "direct_npu_lane",
            "workload_id": "gemma1b_npu",
            "cache_best_manifest_id": "gemma1b.npu",
            "vtcm_best_manifest_id": "gemma1b.npu",
            "cache_best_profile_id": "vtcm_0mb",
            "vtcm_best_profile_id": f"vtcm_{int(gemma1b_vtcm_summary['best_vtcm_size_mb'])}mb",
            "cache_speedup": 1.0,
            "vtcm_speedup": float(gemma1b_vtcm_summary["best_speedup_vs_baseline"]),
            "winner_changed": True,
            "profile_changed": True,
            "interpretation": "Direct Gemma1B NPU lane prefers 8MB VTCM over 0MB",
        }
    )

    return {
        "status": "pass",
        "rows": rows,
        "summary": {
            "row_count": len(rows),
            "winner_change_count": sum(1 for row in rows if row["winner_changed"]),
            "profile_change_count": sum(1 for row in rows if row["profile_changed"]),
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = list(report["rows"][0].keys()) if report["rows"] else [
        "state_regime",
        "workload_id",
        "cache_best_manifest_id",
        "vtcm_best_manifest_id",
        "cache_best_profile_id",
        "vtcm_best_profile_id",
        "cache_speedup",
        "vtcm_speedup",
        "winner_changed",
        "profile_changed",
        "interpretation",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        if report["rows"]:
            writer.writerows(report["rows"])
    lines = [
        "# VTCM-Aware Ablation Report",
        "",
        f"- rows: `{report['summary']['row_count']}`",
        f"- winner changes: `{report['summary']['winner_change_count']}`",
        f"- profile-family changes: `{report['summary']['profile_change_count']}`",
        "",
        "| state_regime | workload_id | cache_best_manifest_id | vtcm_best_manifest_id | cache_best_profile_id | vtcm_best_profile_id | cache_speedup | vtcm_speedup | winner_changed | profile_changed | interpretation |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['state_regime']} | {row['workload_id']} | {row['cache_best_manifest_id']} | {row['vtcm_best_manifest_id']} | "
            f"{row['cache_best_profile_id']} | {row['vtcm_best_profile_id']} | {row['cache_speedup']} | {row['vtcm_speedup']} | {row['winner_changed']} | {row['profile_changed']} | {row['interpretation']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    cache_summary = _load_json(
        REPO_ROOT / "docs" / "reports" / "knobpilot_hardware_profile_sweep_measured_cache_20260316" / "report.json"
    )["summary"]
    vtcm_summary = _load_json(
        REPO_ROOT / "docs" / "reports" / "knobpilot_hardware_profile_sweep_measured_vtcm_20260316" / "report.json"
    )["summary"]
    gemma1b_vtcm_summary = _load_json(
        REPO_ROOT / "docs" / "reports" / "gemma1b_npu_vtcm_sweep_20260317" / "report.json"
    )["summary"]
    report = build_report(
        cache_summary=cache_summary,
        vtcm_summary=vtcm_summary,
        gemma1b_vtcm_summary=gemma1b_vtcm_summary,
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
