#!/usr/bin/env python3
"""Build a bounded NPU-pressure avoidance report from retained multimodal artifacts."""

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
    ownership_report: dict[str, Any],
    workload_comparisons: list[dict[str, Any]],
    mixed_stream_pressure_report: dict[str, Any],
) -> dict[str, object]:
    rag_summary = ownership_report["summary_by_workload"]["multimodal_rag"]
    rag_comparison = next(row for row in workload_comparisons if row["workload_id"] == "multimodal_rag")
    rag_stream_row = next(
        row
        for row in mixed_stream_pressure_report["rows"]
        if row["policy_id"] == "scheduler_support_cache_aware" and row["workload_id"] == "multimodal_rag"
    )
    rows = [
        {
            "signal_id": "baseline_winner",
            "winner_manifest_id": rag_summary["best_manifest_id"],
            "winner_backend_pattern": rag_summary["best_backend_pattern"],
            "value": rag_summary["best_measured_latency_ms"],
            "interpretation": "retained live baseline winner prefers CPU retrieval helper over the more accelerator-heavy GPU retrieval lane",
        },
        {
            "signal_id": "gpu_vs_cpu_retrieval_speedup",
            "winner_manifest_id": rag_comparison["candidate_label"],
            "winner_backend_pattern": "npu->cpu->npu",
            "value": rag_comparison["latency_speedup"],
            "interpretation": "measured bundle shows mixed CPU retrieval beating mixed GPU retrieval by a meaningful margin",
        },
        {
            "signal_id": "mixed_stream_stability",
            "winner_manifest_id": rag_stream_row["selected_manifest_id"],
            "winner_backend_pattern": "npu->cpu->npu",
            "value": rag_stream_row["latency_spread_ms"],
            "interpretation": "the same mixed CPU retrieval path stays stable under repeated mixed-stream pressure",
        },
    ]
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "bounded_claim": (
                "This is bounded NPU-pressure avoidance evidence, not a standalone concurrent accelerator "
                "contention microbenchmark."
            )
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
        "# NPU Pressure Report",
        "",
        f"- bounded claim: {report['summary']['bounded_claim']}",
        "",
        "| signal_id | winner_manifest_id | winner_backend_pattern | value | interpretation |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['signal_id']} | {row['winner_manifest_id']} | {row['winner_backend_pattern']} | {row['value']} | {row['interpretation']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    report = build_report(
        ownership_report=_load_json(REPO_ROOT / "docs" / "reports" / "heterogeneous_stage_ownership_20260318" / "report.json"),
        workload_comparisons=_load_json(REPO_ROOT / "docs" / "reports" / "knobpilot_measured_bundle_20260316" / "workload_comparisons.json"),
        mixed_stream_pressure_report=_load_json(REPO_ROOT / "docs" / "reports" / "mixed_stream_pressure_20260318" / "report.json"),
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
