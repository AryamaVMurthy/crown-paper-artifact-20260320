#!/usr/bin/env python3
"""Explicit smart preload helpers for retained workload manifests."""

from __future__ import annotations

from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import _apply_runtime_reset_stage_ids, run_manifest_pipeline
from executor.manifests import BenchmarkRunManifest, StageExecutionSpec


def reset_preload_state(
    *,
    runtime_reset_stage_ids: tuple[str, ...] | None,
    logs_dir: Path,
) -> None:
    logs_dir.mkdir(parents=True, exist_ok=True)
    _apply_runtime_reset_stage_ids(
        runtime_reset_stage_ids=runtime_reset_stage_ids,
        logs_dir=logs_dir,
    )


def preload_manifests(
    *,
    manifests: list[BenchmarkRunManifest],
    output_dir: Path,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> list[dict[str, object]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for manifest in manifests:
        result = run_manifest_pipeline(
            manifest=manifest,
            logs_dir=output_dir / manifest.manifest_id,
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
        )
        row = {
            "manifest_id": manifest.manifest_id,
            "workload_id": manifest.workload_id,
            "status": result.status,
            "total_latency_ms": float(result.total_latency_ms),
            "primary_latency_ms": float(result.metadata.get("primary_latency_ms", 0.0)),
        }
        rows.append(row)
        if result.status != "pass":
            raise RuntimeError(
                f"Preload failed for manifest {manifest.manifest_id!r}. "
                f"See logs: {output_dir / manifest.manifest_id}"
            )
    return rows
