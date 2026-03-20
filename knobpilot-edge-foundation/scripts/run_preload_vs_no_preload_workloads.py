#!/usr/bin/env python3
"""Compare retained workloads with smart preload disabled or enabled."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import run_manifest_pipeline
from executor.manifests import BenchmarkRunManifest
from executor.workloads import build_live_scheduler_candidate_manifests
from scripts.model_preload_controller import preload_manifests, reset_preload_state


RETAINED_MANIFEST_IDS = {
    "vlm_one_shot": "vlm-one-shot-cpu-small",
    "voice_assistant": "voice-assistant-hybrid-small",
    "multimodal_rag": "multimodal-rag-mixed-cpu",
}


def select_retained_manifests() -> dict[str, BenchmarkRunManifest]:
    candidates = build_live_scheduler_candidate_manifests()
    selected: dict[str, BenchmarkRunManifest] = {}
    for workload_id, manifest_id in RETAINED_MANIFEST_IDS.items():
        manifest = next(
            (item for item in candidates[workload_id] if item.manifest_id == manifest_id),
            None,
        )
        if manifest is None:
            raise RuntimeError(f"Missing retained manifest {manifest_id!r} for workload {workload_id!r}")
        selected[workload_id] = manifest
    return selected


def _runtime_reset_stage_ids(manifest: BenchmarkRunManifest) -> tuple[str, ...]:
    return tuple(stage.stage_id for stage in manifest.stages)


def run_comparison(
    *,
    mode: str,
    output_dir: Path,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, object]:
    manifests = select_retained_manifests()
    output_dir.mkdir(parents=True, exist_ok=True)
    preload_rows: list[dict[str, object]] = []
    rows: list[dict[str, object]] = []

    if mode == "smart_preload":
        preload_rows = preload_manifests(
            manifests=list(manifests.values()),
            output_dir=output_dir / "preload",
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
        )
    elif mode != "no_preload":
        raise ValueError(f"Unsupported mode: {mode}")

    summary_workloads: dict[str, dict[str, float]] = {}
    for workload_id, manifest in manifests.items():
        reset_preload_state(
            runtime_reset_stage_ids=_runtime_reset_stage_ids(manifest) if mode == "no_preload" else None,
            logs_dir=output_dir / workload_id / "reset",
        )
        first = run_manifest_pipeline(
            manifest=manifest,
            logs_dir=output_dir / workload_id / "first_request",
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
        )
        followup = run_manifest_pipeline(
            manifest=manifest,
            logs_dir=output_dir / workload_id / "followup_request",
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
        )
        rows.extend(
            [
                {
                    "workload_id": workload_id,
                    "manifest_id": manifest.manifest_id,
                    "request_kind": "first_request",
                    "status": first.status,
                    "total_latency_ms": float(first.total_latency_ms),
                },
                {
                    "workload_id": workload_id,
                    "manifest_id": manifest.manifest_id,
                    "request_kind": "followup_request",
                    "status": followup.status,
                    "total_latency_ms": float(followup.total_latency_ms),
                },
            ]
        )
        summary_workloads[workload_id] = {
            "first_request_latency_ms": float(first.total_latency_ms),
            "followup_request_latency_ms": float(followup.total_latency_ms),
            "speedup_followup_vs_first": float(first.total_latency_ms) / float(followup.total_latency_ms),
        }

    return {
        "summary": {
            "mode": mode,
            "workloads": summary_workloads,
        },
        "preload_rows": preload_rows,
        "rows": rows,
    }


def write_report(output_dir: Path, payload: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [f"# Preload Comparison ({payload['summary']['mode']})", ""]
    for workload_id, summary in payload["summary"]["workloads"].items():
        lines.append(
            f"- `{workload_id}` first=`{summary['first_request_latency_ms']}` "
            f"followup=`{summary['followup_request_latency_ms']}` "
            f"speedup=`{summary['speedup_followup_vs_first']:.6f}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("no_preload", "smart_preload"), required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--image-host-path", type=Path)
    parser.add_argument("--app-apk-path", type=Path)
    parser.add_argument("--test-apk-path", type=Path)
    args = parser.parse_args(argv)

    payload = run_comparison(
        mode=args.mode,
        output_dir=args.output_dir,
        image_host_path=args.image_host_path,
        app_apk_path=args.app_apk_path,
        test_apk_path=args.test_apk_path,
    )
    write_report(args.output_dir, payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
