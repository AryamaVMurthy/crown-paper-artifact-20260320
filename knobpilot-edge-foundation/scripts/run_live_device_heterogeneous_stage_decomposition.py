#!/usr/bin/env python3
"""Run and summarize retained heterogeneous stage decomposition workloads."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.ingest import build_repo_measured_context
from executor.device_workloads import run_manifest_pipeline
from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot
from executor.workloads import build_live_scheduler_candidate_manifests
from scheduler.planner import SupportAwareScheduler
from simulator.model import HybridSimulator
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


DEFAULT_MANIFEST_IDS = (
    "vlm-one-shot-cpu-small",
    "vlm-one-shot-npu-small",
    "voice-assistant-cpu-small",
    "voice-assistant-hybrid-small",
    "multimodal-rag-mixed-gpu",
    "multimodal-rag-mixed-cpu",
)


def _classify_backend_pattern(stage_ids: list[str]) -> tuple[str, str]:
    backends = [stage_id.rsplit(".", 1)[-1] for stage_id in stage_ids]
    backend_pattern = "->".join(backends)
    ownership_class = "heterogeneous" if len(set(backends)) > 1 else "homogeneous"
    return backend_pattern, ownership_class


def _build_scheduler() -> SupportAwareScheduler:
    measured_context = build_repo_measured_context(REPO_ROOT)
    registry = build_default_registry()
    catalog = build_default_catalog(registry)
    simulator = HybridSimulator()
    simulator.fit(measured_context.calibration_samples)
    return SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)


def _build_manifest_lookup() -> dict[str, BenchmarkRunManifest]:
    lookup: dict[str, BenchmarkRunManifest] = {}
    for manifests in build_live_scheduler_candidate_manifests().values():
        for manifest in manifests:
            lookup[manifest.manifest_id] = manifest
    return lookup


def summarize_workloads(*, workloads: list[dict[str, Any]], transfer_by_manifest: dict[str, float]) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for workload in workloads:
        if workload.get("status") != "pass":
            continue
        manifest_id = str(workload["manifest_id"])
        metadata = workload.get("metadata", {})
        primary_stage_ids = list(metadata.get("primary_stage_ids", []))
        if not primary_stage_ids:
            continue
        backend_pattern, ownership_class = _classify_backend_pattern(primary_stage_ids)
        primary_latency_ms = float(metadata.get("primary_latency_ms", workload["total_latency_ms"]))
        validation_latency_ms = float(metadata.get("validation_latency_ms", 0.0))
        validation_share_pct = (
            100.0 * validation_latency_ms / (primary_latency_ms + validation_latency_ms)
            if (primary_latency_ms + validation_latency_ms) > 0.0
            else 0.0
        )
        rows.append(
            {
                "workload_id": str(workload["workload_id"]),
                "manifest_id": manifest_id,
                "stage_ids": primary_stage_ids,
                "backend_pattern": backend_pattern,
                "ownership_class": ownership_class,
                "stage_count": len(primary_stage_ids),
                "primary_latency_ms": primary_latency_ms,
                "validation_latency_ms": validation_latency_ms,
                "validation_share_pct": validation_share_pct,
                "total_latency_ms": float(workload["total_latency_ms"]),
                "predicted_transfer_mb": float(transfer_by_manifest.get(manifest_id, 0.0)),
                "warm_preserved_stage_ids": list(metadata.get("warm_preserved_stage_ids", [])),
                "validation_stage_ids": list(metadata.get("validation_stage_ids", [])),
            }
        )
    if not rows:
        raise ValueError("No passing workload rows were available for decomposition")
    summary_by_workload: dict[str, dict[str, object]] = {}
    for workload_id in sorted({str(row["workload_id"]) for row in rows}):
        workload_rows = [row for row in rows if row["workload_id"] == workload_id]
        best_row = min(workload_rows, key=lambda row: float(row["total_latency_ms"]))
        summary_by_workload[workload_id] = {
            "best_manifest_id": best_row["manifest_id"],
            "best_total_latency_ms": best_row["total_latency_ms"],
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
        "backend_pattern",
        "ownership_class",
        "stage_count",
        "primary_latency_ms",
        "validation_latency_ms",
        "validation_share_pct",
        "total_latency_ms",
        "predicted_transfer_mb",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({key: row[key] for key in fieldnames})
    lines = [
        "# Live Heterogeneous Stage Decomposition",
        "",
        f"- row count: `{report['row_count']}`",
        "",
    ]
    for workload_id, summary in sorted(report["summary_by_workload"].items()):
        lines.extend(
            [
                f"## {workload_id}",
                "",
                f"- best manifest: `{summary['best_manifest_id']}`",
                f"- best total latency ms: `{summary['best_total_latency_ms']}`",
                f"- backend pattern: `{summary['best_backend_pattern']}`",
                f"- ownership class: `{summary['ownership_class']}`",
                "",
            ]
        )
    lines.extend(
        [
            "| workload_id | manifest_id | backend_pattern | ownership_class | primary_latency_ms | validation_latency_ms | validation_share_pct | total_latency_ms | predicted_transfer_mb |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in report["rows"]:
        lines.append(
            f"| {row['workload_id']} | {row['manifest_id']} | {row['backend_pattern']} | {row['ownership_class']} | "
            f"{row['primary_latency_ms']} | {row['validation_latency_ms']} | {row['validation_share_pct']} | "
            f"{row['total_latency_ms']} | {row['predicted_transfer_mb']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--manifest-ids", default=",".join(DEFAULT_MANIFEST_IDS))
    parser.add_argument("--image-host-path", type=Path, default=None)
    parser.add_argument("--app-apk-path", type=Path, default=None)
    parser.add_argument("--test-apk-path", type=Path, default=None)
    args = parser.parse_args(argv)

    manifest_ids = tuple(part.strip() for part in args.manifest_ids.split(",") if part.strip())
    if not manifest_ids:
        raise ValueError("At least one manifest id is required")

    manifest_lookup = _build_manifest_lookup()
    missing = sorted(set(manifest_ids) - set(manifest_lookup))
    if missing:
        raise ValueError(f"Unknown manifest ids: {', '.join(missing)}")

    scheduler = _build_scheduler()
    runtime_state = RuntimeStateSnapshot(queue_depth=1, thermal_headroom=0.8)
    workloads: list[dict[str, Any]] = []
    transfer_by_manifest: dict[str, float] = {}
    logs_root = args.output_dir / "logs"
    logs_root.mkdir(parents=True, exist_ok=True)
    for manifest_id in manifest_ids:
        manifest = manifest_lookup[manifest_id]
        estimate = scheduler.simulator.estimate_plan(
            manifest=manifest,
            registry=scheduler.registry,
            catalog=scheduler.catalog,
            runtime_state=runtime_state,
        )
        transfer_by_manifest[manifest_id] = float(estimate.total_transfer_mb)
        result = run_manifest_pipeline(
            manifest=manifest,
            logs_dir=logs_root / manifest.workload_id / manifest.manifest_id,
            image_host_path=args.image_host_path,
            app_apk_path=args.app_apk_path,
            test_apk_path=args.test_apk_path,
        )
        workloads.append(result.to_dict())
    report = summarize_workloads(workloads=workloads, transfer_by_manifest=transfer_by_manifest)
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
