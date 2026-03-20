#!/usr/bin/env python3
"""Build a repeated-run backend/state closure report for retained workloads."""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _percentile(sorted_values: list[float], fraction: float) -> float:
    if not sorted_values:
        raise ValueError("percentile requires non-empty values")
    if len(sorted_values) == 1:
        return sorted_values[0]
    index = (len(sorted_values) - 1) * fraction
    lower = math.floor(index)
    upper = math.ceil(index)
    if lower == upper:
        return sorted_values[lower]
    weight = index - lower
    return sorted_values[lower] * (1.0 - weight) + sorted_values[upper] * weight


def _backend_family(manifest_id: str) -> str:
    if manifest_id.startswith("vlm-one-shot-"):
        return "cpu" if "cpu" in manifest_id else "npu_only"
    if manifest_id.startswith("voice-assistant-"):
        if "hybrid" in manifest_id:
            return "heterogeneous_cpu_npu"
        if "-npu-" in manifest_id:
            return "npu_only"
        return "cpu"
    if manifest_id.startswith("multimodal-rag-"):
        if "mixed-cpu" in manifest_id:
            return "heterogeneous_npu_cpu_npu"
        if "mixed-gpu" in manifest_id:
            return "heterogeneous_npu_gpu_npu"
    return manifest_id


def _best_repeated_row(*, workload_id: str, state_regime: str, rows: list[dict[str, Any]]) -> dict[str, object]:
    grouped: dict[str, list[float]] = {}
    for row in rows:
        if row.get("status") != "pass" or not row.get("semantic_pass", False):
            continue
        grouped.setdefault(str(row["manifest_id"]), []).append(float(row["total_latency_ms"]))
    if not grouped:
        raise ValueError(f"No passing repeated rows for {workload_id} {state_regime}")
    manifest_id, values = min(grouped.items(), key=lambda item: mean(item[1]))
    values = sorted(values)
    return {
        "workload_id": workload_id,
        "state_regime": state_regime,
        "winner_backend_family": _backend_family(manifest_id),
        "winner_manifest_id": manifest_id,
        "repeat_count": len(values),
        "mean_latency_ms": mean(values),
        "p50_latency_ms": _percentile(values, 0.50),
        "p95_latency_ms": _percentile(values, 0.95),
        "spread_ms": max(values) - min(values),
        "evidence_note": "repeated direct warm-state study" if state_regime == "warm_cache" else "repeated direct true-reset study",
    }


def _voice_reset_row(*, reset_stream_report: dict[str, Any]) -> dict[str, object]:
    summary = reset_stream_report.get("summary")
    rows = reset_stream_report.get("rows")
    if not isinstance(summary, dict) or not isinstance(rows, list) or not rows:
        raise ValueError("voice reset stream report must contain non-empty rows and summary")
    manifest_id = str(summary["stable_manifest_id"])
    latencies = sorted(float(row["measured_latency_ms"]) for row in rows)
    return {
        "workload_id": "voice_assistant",
        "state_regime": "true_reset",
        "winner_backend_family": _backend_family(manifest_id),
        "winner_manifest_id": manifest_id,
        "repeat_count": len(latencies),
        "mean_latency_ms": mean(latencies),
        "p50_latency_ms": _percentile(latencies, 0.50),
        "p95_latency_ms": _percentile(latencies, 0.95),
        "spread_ms": max(latencies) - min(latencies),
        "evidence_note": "reset-heavy live stream closure",
    }


def _stream_repeated_row(
    *,
    workload_id: str,
    state_regime: str,
    stream_report: dict[str, Any],
    step_token: str,
    evidence_note: str,
) -> dict[str, object]:
    policies = stream_report.get("policies")
    if not isinstance(policies, list) or not policies:
        raise ValueError("stream_report.policies must be a non-empty list")
    manifest_ids: set[str] = set()
    latencies: list[float] = []
    for policy in policies:
        if float(policy.get("pass_rate", 0.0)) <= 0.0:
            continue
        for step in policy.get("steps", []):
            if step.get("workload_id") != workload_id:
                continue
            if step_token not in str(step.get("step_id", "")):
                continue
            manifest_list = step.get("selected_manifest_ids")
            measured_latency = step.get("measured_latency_ms")
            if not isinstance(manifest_list, list) or not manifest_list or not isinstance(measured_latency, dict):
                continue
            manifest_ids.add(str(manifest_list[0]))
            latencies.append(float(measured_latency["mean"]))
    if not latencies:
        raise ValueError(f"No repeated stream rows found for {workload_id} {state_regime}")
    manifest_id = next(iter(manifest_ids)) if len(manifest_ids) == 1 else ""
    latencies = sorted(latencies)
    return {
        "workload_id": workload_id,
        "state_regime": state_regime,
        "winner_backend_family": _backend_family(manifest_id),
        "winner_manifest_id": manifest_id,
        "repeat_count": len(latencies),
        "mean_latency_ms": mean(latencies),
        "p50_latency_ms": _percentile(latencies, 0.50),
        "p95_latency_ms": _percentile(latencies, 0.95),
        "spread_ms": max(latencies) - min(latencies),
        "evidence_note": evidence_note,
    }


def build_report(
    *,
    vlm_warm_rows: list[dict[str, Any]],
    vlm_reset_rows: list[dict[str, Any]],
    voice_warm_rows: list[dict[str, Any]],
    voice_reset_stream_report: dict[str, Any] | None = None,
    rag_warm_stream_report: dict[str, Any] | None = None,
    rag_reset_stream_report: dict[str, Any] | None = None,
) -> dict[str, object]:
    rows = [
        _best_repeated_row(workload_id="vlm_one_shot", state_regime="warm_cache", rows=vlm_warm_rows),
        _best_repeated_row(workload_id="vlm_one_shot", state_regime="true_reset", rows=vlm_reset_rows),
        _best_repeated_row(workload_id="voice_assistant", state_regime="warm_cache", rows=voice_warm_rows),
    ]
    if voice_reset_stream_report is not None:
        rows.append(_voice_reset_row(reset_stream_report=voice_reset_stream_report))
    if rag_warm_stream_report is not None:
        rows.append(
            _stream_repeated_row(
                workload_id="multimodal_rag",
                state_regime="warm_cache",
                stream_report=rag_warm_stream_report,
                step_token="rag-repeat",
                evidence_note="repeated hot-stream closure",
            )
        )
    if rag_reset_stream_report is not None:
        rows.append(
            _stream_repeated_row(
                workload_id="multimodal_rag",
                state_regime="true_reset",
                stream_report=rag_reset_stream_report,
                step_token="rag-reset",
                evidence_note="reset-heavy live stream closure",
            )
        )
    coverage_gaps = [
    ]
    if rag_warm_stream_report is None or rag_reset_stream_report is None:
        missing = []
        if rag_warm_stream_report is None:
            missing.append("warm_cache")
        if rag_reset_stream_report is None:
            missing.append("true_reset")
        coverage_gaps.append(
            {
                "workload_id": "multimodal_rag",
                "missing_state_regimes": missing,
                "reason": "no retained repeated warm/reset live-state study exists yet",
            }
        )
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "repeated_region_count": len(rows),
            "coverage_gaps": coverage_gaps,
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = [
        "workload_id",
        "state_regime",
        "winner_backend_family",
        "winner_manifest_id",
        "repeat_count",
        "mean_latency_ms",
        "p50_latency_ms",
        "p95_latency_ms",
        "spread_ms",
        "evidence_note",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({key: row[key] for key in fieldnames})
    lines = [
        "# Repeated Backend-State Closure Report",
        "",
        f"- repeated regions: `{report['summary']['repeated_region_count']}`",
        "",
        "| workload_id | state_regime | winner_backend_family | winner_manifest_id | repeat_count | mean_latency_ms | p50_latency_ms | p95_latency_ms | spread_ms | evidence_note |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['workload_id']} | {row['state_regime']} | {row['winner_backend_family']} | {row['winner_manifest_id']} | "
            f"{row['repeat_count']} | {row['mean_latency_ms']} | {row['p50_latency_ms']} | {row['p95_latency_ms']} | {row['spread_ms']} | {row['evidence_note']} |"
        )
    lines.extend(["", "## Coverage gaps", ""])
    for gap in report["summary"]["coverage_gaps"]:
        lines.append(
            f"- `{gap['workload_id']}` missing `{', '.join(gap['missing_state_regimes'])}`: {gap['reason']}"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    vlm_warm_rows = _load_json(REPO_ROOT / "docs" / "reports" / "fastvlm_warm_state_study_20260316" / "report.json")["rows"]
    vlm_reset_rows = _load_json(REPO_ROOT / "docs" / "reports" / "fastvlm_reset_state_study_20260316" / "report.json")["rows"]
    voice_warm_rows = _load_json(REPO_ROOT / "docs" / "reports" / "voice_assistant_warm_state_study_20260316" / "report.json")["rows"]
    voice_reset_stream_report = _load_json(
        REPO_ROOT / "docs" / "reports" / "voice_reset_stream_20260318" / "report.json"
    )
    rag_warm_path = REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_rag_repeat_hot_20260318_rerun" / "holdout_report.json"
    rag_reset_path = REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_rag_reset_cold_20260318" / "holdout_report.json"
    report = build_report(
        vlm_warm_rows=vlm_warm_rows,
        vlm_reset_rows=vlm_reset_rows,
        voice_warm_rows=voice_warm_rows,
        voice_reset_stream_report=voice_reset_stream_report,
        rag_warm_stream_report=_load_json(rag_warm_path) if rag_warm_path.is_file() else None,
        rag_reset_stream_report=_load_json(rag_reset_path) if rag_reset_path.is_file() else None,
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
