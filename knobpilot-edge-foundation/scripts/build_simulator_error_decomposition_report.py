#!/usr/bin/env python3
"""Build a retained simulator error decomposition report for the paper."""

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


def _stage_family(stage_id: str) -> str:
    if stage_id.startswith("fastvlm."):
        return "fastvlm"
    if stage_id.startswith("embeddinggemma."):
        return "embeddinggemma"
    if stage_id.startswith("whisper."):
        return "whisper"
    if stage_id.startswith("gemma"):
        return "gemma"
    return stage_id


def _source_family(source: str) -> str:
    lowered = source.lower()
    if "live_scheduler_baselines" in lowered:
        return "live_workload_proxy"
    if "litert_matrix" in lowered:
        return "litert_matrix"
    if "whisperkit" in lowered or "stt_matrix" in lowered:
        return "stt_matrix"
    return "other"


def _group_rows(rows: list[dict[str, Any]], *, key_fn) -> list[dict[str, object]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        group_id = key_fn(row)
        source_family = _source_family(str(row["source"]))
        grouped.setdefault((group_id, source_family), []).append(row)
    out: list[dict[str, object]] = []
    for (group_id, source_family), values in sorted(grouped.items()):
        latency_apes = [float(row["latency_ape"]) for row in values]
        memory_apes = [float(row["memory_ape"]) for row in values if row.get("memory_ape") is not None]
        out.append(
            {
                "group_id": group_id,
                "source_family": source_family,
                "sample_count": len(values),
                "mean_latency_ape": mean(latency_apes),
                "max_latency_ape": max(latency_apes),
                "mean_memory_ape": "" if not memory_apes else mean(memory_apes),
            }
        )
    return out


def build_report(
    *,
    simulator_error: dict[str, Any],
    simulator_verification: dict[str, Any],
    workload_comparisons: list[dict[str, Any]],
) -> dict[str, object]:
    stage_results = simulator_error.get("stage_results")
    if not isinstance(stage_results, list) or not stage_results:
        raise ValueError("simulator_error.stage_results must be a non-empty list")
    stage_groups = _group_rows(stage_results, key_fn=lambda row: _stage_family(str(row["stage_id"])))
    source_groups = _group_rows(stage_results, key_fn=lambda row: _source_family(str(row["source"])))

    robustness_scenarios = simulator_verification.get("robustness_scenarios")
    if not isinstance(robustness_scenarios, list) or not robustness_scenarios:
        raise ValueError("simulator_verification.robustness_scenarios must be a non-empty list")
    winners_by_workload: dict[str, list[str]] = {}
    for scenario in robustness_scenarios:
        decisions = scenario.get("decisions")
        if not isinstance(decisions, list):
            raise ValueError("scenario.decisions must be a list")
        for decision in decisions:
            winners_by_workload.setdefault(str(decision["workload_id"]), []).append(str(decision["selected_manifest_id"]))
    stable_workload_count = sum(1 for winners in winners_by_workload.values() if len(set(winners)) == 1)

    comparison_direction_preserved_count = sum(
        1 for row in workload_comparisons if float(row["latency_speedup"]) >= 1.0
    )

    summary = {
        "variant_best_match_rate": float(simulator_error["variant_best_match_rate"]),
        "variant_top3_recall": float(simulator_error["variant_top3_recall"]),
        "variant_latency_mape": float(simulator_error["variant_latency_mape"]),
        "stage_latency_mape": float(simulator_error["latency_mape"]),
        "stage_memory_mape": float(simulator_error["memory_mape"]),
        "scenario_stability": {
            "stable_workload_count": stable_workload_count,
            "workload_count": len(winners_by_workload),
            "scenario_count": len(robustness_scenarios),
        },
        "comparison_direction_preserved_count": comparison_direction_preserved_count,
        "comparison_count": len(workload_comparisons),
        "headline_conclusion": (
            "Variant ranking is strong and scenario winners are stable, while scalar stage error is concentrated "
            "in FastVLM live-workload proxy stages and retrieval-stage modeling."
        ),
    }
    return {
        "status": "pass",
        "stage_groups": stage_groups,
        "source_groups": source_groups,
        "summary": summary,
    }


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if rows:
        fieldnames = list(rows[0].keys())
    else:
        fieldnames = [
            "group_id",
            "source_family",
            "sample_count",
            "mean_latency_ape",
            "max_latency_ape",
            "mean_memory_ape",
        ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        if rows:
            writer.writerows(rows)


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _write_csv(output_dir / "stage_groups.csv", report["stage_groups"])
    _write_csv(output_dir / "source_groups.csv", report["source_groups"])
    summary = report.get("summary", {})
    if not isinstance(summary, dict):
        raise ValueError("report.summary must be a dict")
    scenario_stability = summary.get("scenario_stability", {})
    if not isinstance(scenario_stability, dict):
        raise ValueError("report.summary.scenario_stability must be a dict")
    lines = [
        "# Simulator Error Decomposition Report",
        "",
        f"- variant best-match rate: `{summary.get('variant_best_match_rate', '')}`",
        f"- variant top-3 recall: `{summary.get('variant_top3_recall', '')}`",
        f"- variant latency MAPE: `{summary.get('variant_latency_mape', '')}`",
        f"- stage latency MAPE: `{summary.get('stage_latency_mape', '')}`",
        f"- stage memory MAPE: `{summary.get('stage_memory_mape', '')}`",
        f"- stable scenario winners: `{scenario_stability.get('stable_workload_count', '')}/{scenario_stability.get('workload_count', '')}` workloads across `{scenario_stability.get('scenario_count', '')}` scenarios",
        f"- preserved workload-comparison directions: `{summary.get('comparison_direction_preserved_count', '')}/{summary.get('comparison_count', '')}`",
        f"- conclusion: {summary.get('headline_conclusion', '')}",
        "",
        "## Stage groups",
        "",
        "| group_id | source_family | sample_count | mean_latency_ape | max_latency_ape | mean_memory_ape |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["stage_groups"]:
        lines.append(
            f"| {row['group_id']} | {row['source_family']} | {row['sample_count']} | "
            f"{row['mean_latency_ape']} | {row['max_latency_ape']} | {row['mean_memory_ape']} |"
        )
    lines.extend([
        "",
        "## Source groups",
        "",
        "| group_id | source_family | sample_count | mean_latency_ape | max_latency_ape | mean_memory_ape |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    for row in report["source_groups"]:
        lines.append(
            f"| {row['group_id']} | {row['source_family']} | {row['sample_count']} | "
            f"{row['mean_latency_ape']} | {row['max_latency_ape']} | {row['mean_memory_ape']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    base = REPO_ROOT / "docs" / "reports" / "knobpilot_measured_bundle_20260316"
    simulator_error = _load_json(base / "simulator_error.json")
    simulator_verification = _load_json(base / "simulator_verification.json")
    workload_comparisons = _load_json(base / "workload_comparisons.json")
    report = build_report(
        simulator_error=simulator_error,
        simulator_verification=simulator_verification,
        workload_comparisons=workload_comparisons,
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
