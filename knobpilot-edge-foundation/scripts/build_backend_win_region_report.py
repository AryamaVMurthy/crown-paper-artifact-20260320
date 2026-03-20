#!/usr/bin/env python3
"""Build a retained backend/state win-region report for the paper."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _backend_family_for_manifest(manifest_id: str, backend_pattern: str) -> str:
    if manifest_id.startswith("vlm-one-shot-"):
        return "cpu" if backend_pattern == "cpu" else "npu_only"
    if manifest_id.startswith("voice-assistant-"):
        return "heterogeneous_cpu_npu" if backend_pattern == "cpu->npu" else "cpu"
    if manifest_id.startswith("multimodal-rag-"):
        if backend_pattern == "npu->cpu->npu":
            return "heterogeneous_npu_cpu_npu"
        if backend_pattern == "npu->gpu->npu":
            return "heterogeneous_npu_gpu_npu"
    return backend_pattern


def build_report(
    *,
    baseline_rows: list[dict[str, Any]],
    ownership_summary: list[dict[str, Any]],
    warm_summary: dict[str, Any],
    reset_summary: dict[str, Any],
    resident_surface: dict[str, Any],
) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    ownership_lookup = {row["workload_id"]: row for row in ownership_summary}
    for row in baseline_rows:
        workload_id = str(row["workload_id"])
        ownership = ownership_lookup[workload_id]
        rows.append(
            {
                "workload_id": workload_id,
                "state_regime": "cold_cache",
                "winner_backend_family": _backend_family_for_manifest(
                    str(ownership["best_manifest_id"]),
                    str(ownership["best_backend_pattern"]),
                ),
                "winner_manifest_id": str(ownership["best_manifest_id"]),
                "ownership_class": str(ownership["ownership_class"]),
                "headline_speedup": float(row["speedup_vs_baseline"]),
                "evidence_note": "retained live baseline suite",
            }
        )

    warm_manifests = warm_summary.get("manifests", {})
    if not isinstance(warm_manifests, dict):
        raise ValueError("warm_summary.manifests must be a dict")
    best_warm_manifest_id, best_warm_row = max(
        warm_manifests.items(),
        key=lambda item: float(item[1]["warm_total_speedup"]),
    )
    rows.append(
        {
            "workload_id": "vlm_one_shot",
            "state_regime": "warm_cache",
            "winner_backend_family": "cpu" if best_warm_row["backend"] == "cpu" else "npu_only",
            "winner_manifest_id": best_warm_manifest_id,
            "ownership_class": "homogeneous",
            "headline_speedup": float(best_warm_row["warm_total_speedup"]),
            "evidence_note": "FastVLM warm-state study",
        }
    )

    reset_manifests = reset_summary.get("manifests", {})
    if not isinstance(reset_manifests, dict):
        raise ValueError("reset_summary.manifests must be a dict")
    best_reset_manifest_id, best_reset_row = min(
        reset_manifests.items(),
        key=lambda item: float(item[1]["mean_total_latency_ms"]),
    )
    rows.append(
        {
            "workload_id": "vlm_one_shot",
            "state_regime": "true_reset",
            "winner_backend_family": "cpu" if best_reset_row["backend"] == "cpu" else "npu_only",
            "winner_manifest_id": best_reset_manifest_id,
            "ownership_class": "homogeneous",
            "headline_speedup": 1.0,
            "evidence_note": "FastVLM true-reset study",
        }
    )

    rows.append(
        {
            "workload_id": "gemma1b_cpu_resident_window",
            "state_regime": "warm_resident",
            "winner_backend_family": "cpu",
            "winner_manifest_id": "gemma1b.cpu.resident_window",
            "ownership_class": "homogeneous",
            "headline_speedup": float(resident_surface["best_preload_inclusive_speedup"]),
            "evidence_note": (
                f"Resident-window optimization surface; best at {resident_surface['best_request_count']} "
                f"requests with {resident_surface['best_num_cpu_threads']} CPU threads"
            ),
        }
    )

    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = [
        "workload_id",
        "state_regime",
        "winner_backend_family",
        "winner_manifest_id",
        "ownership_class",
        "headline_speedup",
        "evidence_note",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({key: row[key] for key in fieldnames})
    lines = [
        "# Backend Win-Region Report",
        "",
        f"- row count: `{report['row_count']}`",
        "",
        "| workload_id | state_regime | winner_backend_family | winner_manifest_id | ownership_class | headline_speedup | evidence_note |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['workload_id']} | {row['state_regime']} | {row['winner_backend_family']} | "
            f"{row['winner_manifest_id']} | {row['ownership_class']} | {row['headline_speedup']} | {row['evidence_note']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--figures-dir",
        type=Path,
        default=REPO_ROOT / "docs" / "papers" / "sm8750_cases_20260316" / "figures",
    )
    args = parser.parse_args(argv)

    baseline_rows = _load_csv_rows(args.figures_dir / "workload_scheduler_results.csv")
    ownership_summary = _load_csv_rows(args.figures_dir / "heterogeneous_ownership_summary.csv")
    warm_summary = json.loads(
        (REPO_ROOT / "docs" / "reports" / "fastvlm_warm_state_study_20260316" / "report.json").read_text(encoding="utf-8")
    )["summary"]
    reset_summary = json.loads(
        (REPO_ROOT / "docs" / "reports" / "fastvlm_reset_state_study_20260316" / "report.json").read_text(encoding="utf-8")
    )["summary"]
    resident_surface = json.loads(
        (REPO_ROOT / "docs" / "reports" / "gemma1b_cpu_service_optimization_surface_20260317" / "surface.json").read_text(encoding="utf-8")
    )
    report = build_report(
        baseline_rows=baseline_rows,
        ownership_summary=ownership_summary,
        warm_summary=warm_summary,
        reset_summary=reset_summary,
        resident_surface=resident_surface,
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
