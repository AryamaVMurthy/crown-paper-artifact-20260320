#!/usr/bin/env python3
"""Build a retained heterogeneous stage-ownership report from baseline reports."""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from typing import Any


def _is_finite_positive_number(value: object) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(float(value)) and float(value) > 0.0


def _classify_backend_pattern(stage_ids: list[str]) -> tuple[str, str]:
    backends = [stage_id.rsplit(".", 1)[-1] for stage_id in stage_ids]
    backend_pattern = "->".join(backends)
    ownership_class = "heterogeneous" if len(set(backends)) > 1 else "homogeneous"
    return backend_pattern, ownership_class


def _candidate_row(*, workload_id: str, candidate: dict[str, Any], source_report_path: Path) -> dict[str, object] | None:
    stage_ids = candidate.get("stage_ids")
    measured_latency_ms = candidate.get("measured_latency_ms")
    predicted_latency_ms = candidate.get("predicted_latency_ms")
    predicted_transfer_mb = candidate.get("predicted_transfer_mb")
    if not isinstance(stage_ids, list) or not stage_ids or not all(isinstance(stage_id, str) and stage_id for stage_id in stage_ids):
        return None
    if not _is_finite_positive_number(measured_latency_ms):
        return None
    if predicted_latency_ms is not None and not _is_finite_positive_number(predicted_latency_ms):
        return None
    if not _is_finite_positive_number(predicted_transfer_mb):
        return None
    backend_pattern, ownership_class = _classify_backend_pattern(stage_ids)
    return {
        "workload_id": workload_id,
        "manifest_id": str(candidate["manifest_id"]),
        "policy": str(candidate.get("policy", "unlabelled")),
        "stage_ids": stage_ids,
        "stage_count": len(stage_ids),
        "ownership_class": ownership_class,
        "backend_pattern": backend_pattern,
        "predicted_latency_ms": float(predicted_latency_ms) if predicted_latency_ms is not None else None,
        "predicted_transfer_mb": float(predicted_transfer_mb),
        "measured_latency_ms": float(measured_latency_ms),
        "selected_by_scheduler": bool(candidate.get("selected_by_scheduler", False)),
        "measured_best": bool(candidate.get("measured_best", False)),
        "source_report_path": str(source_report_path),
    }


def build_report(report_paths: list[Path]) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for report_path in report_paths:
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        if payload.get("status") != "pass":
            continue
        workloads = payload.get("workloads")
        if not isinstance(workloads, list):
            continue
        for workload in workloads:
            workload_id = workload.get("workload_id")
            candidates = workload.get("candidates")
            if not isinstance(workload_id, str) or not isinstance(candidates, list):
                continue
            for candidate in candidates:
                if not isinstance(candidate, dict):
                    continue
                row = _candidate_row(workload_id=workload_id, candidate=candidate, source_report_path=report_path)
                if row is not None:
                    rows.append(row)
    if not rows:
        raise ValueError("No retained heterogeneous ownership rows were found")

    summary_by_workload: dict[str, dict[str, object]] = {}
    for workload_id in sorted({str(row["workload_id"]) for row in rows}):
        workload_rows = [row for row in rows if row["workload_id"] == workload_id]
        best_row = min(workload_rows, key=lambda row: float(row["measured_latency_ms"]))
        summary_by_workload[workload_id] = {
            "best_manifest_id": best_row["manifest_id"],
            "best_measured_latency_ms": best_row["measured_latency_ms"],
            "best_backend_pattern": best_row["backend_pattern"],
            "ownership_class": best_row["ownership_class"],
        }

    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary_by_workload": summary_by_workload,
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    fieldnames = [
        "workload_id",
        "manifest_id",
        "policy",
        "stage_count",
        "ownership_class",
        "backend_pattern",
        "predicted_latency_ms",
        "predicted_transfer_mb",
        "measured_latency_ms",
        "selected_by_scheduler",
        "measured_best",
        "source_report_path",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({key: row[key] for key in fieldnames})

    lines = [
        "# Heterogeneous Stage Ownership Report",
        "",
        f"- row count: `{report['row_count']}`",
        "",
        "## Best per workload",
        "",
    ]
    for workload_id, summary in sorted(report["summary_by_workload"].items()):
        lines.extend(
            [
                f"### {workload_id}",
                "",
                f"- best manifest: `{summary['best_manifest_id']}`",
                f"- best measured latency ms: `{summary['best_measured_latency_ms']}`",
                f"- backend pattern: `{summary['best_backend_pattern']}`",
                f"- ownership class: `{summary['ownership_class']}`",
                "",
            ]
        )
    lines.extend(
        [
            "| workload_id | manifest_id | policy | ownership_class | backend_pattern | measured_latency_ms | predicted_transfer_mb | selected_by_scheduler | measured_best |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in report["rows"]:
        lines.append(
            f"| {row['workload_id']} | {row['manifest_id']} | {row['policy']} | "
            f"{row['ownership_class']} | {row['backend_pattern']} | {row['measured_latency_ms']} | "
            f"{row['predicted_transfer_mb']} | {row['selected_by_scheduler']} | {row['measured_best']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("report_paths", nargs="+", type=Path)
    args = parser.parse_args(argv)
    report = build_report(args.report_paths)
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
