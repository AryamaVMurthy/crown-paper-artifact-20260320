#!/usr/bin/env python3
"""Run the full KnobPilot repo-side pipeline in one command."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.acceptance import (
    acceptance_report_from_dict,
    build_end_to_end_acceptance_report,
    write_acceptance_report,
)
from executor.device_workloads import run_live_device_holdout, run_live_device_workloads
from executor.workloads import build_quality_bounded_candidate_manifests


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--min-loops", type=int, default=25)
    parser.add_argument("--max-loops", type=int, default=25)
    parser.add_argument("--interval-minutes", type=int, default=10)
    parser.add_argument("--start-time", default="2026-03-16T10:00:00+05:30")
    parser.add_argument("--runner-cmd", nargs="+")
    parser.add_argument("--run-live-device", action="store_true")
    parser.add_argument("--run-live-device-holdout", action="store_true")
    parser.add_argument("--live-image-path", type=Path)
    parser.add_argument("--app-apk-path", type=Path)
    parser.add_argument("--test-apk-path", type=Path)
    parser.add_argument("--live-repeat-count", type=int, default=2)
    parser.add_argument("--live-cooldown-seconds", type=float, default=5.0)
    return parser.parse_args()


def _run(command: list[str]) -> None:
    result = subprocess.run(command, cwd=REPO_ROOT, check=False, text=True, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed with rc={result.returncode}: {' '.join(command)}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_status(
    *,
    output_dir: Path,
    simulator_verification: dict[str, object],
    acceptance_report: dict[str, object],
    ledger: dict[str, object],
    interval_schedule: dict[str, object],
    scored_workloads: list[dict[str, object]],
    measured_bundle_dir: Path,
    device_execution_report: dict[str, object] | None = None,
    device_holdout_report: dict[str, object] | None = None,
) -> None:
    measurement_required_loops = sum(
        1 for loop in ledger["loops"] if loop.get("measurement_required")
    )
    calibration_samples = json.loads(
        (measured_bundle_dir / "calibration_samples.json").read_text(encoding="utf-8")
    )
    experiment_results = json.loads(
        (measured_bundle_dir / "experiment_results.json").read_text(encoding="utf-8")
    )
    status = {
        "simulator_status": simulator_verification["status"],
        "acceptance_status": acceptance_report["overall_status"],
        "acceptance_pass_count": acceptance_report["pass_count"],
        "acceptance_fail_count": acceptance_report["fail_count"],
        "latency_mape": simulator_verification["latency_mape"],
        "memory_mape": simulator_verification["memory_mape"],
        "variant_best_match_rate": simulator_verification["variant_best_match_rate"],
        "variant_latency_mape": simulator_verification["variant_latency_mape"],
        "variant_top3_recall": simulator_verification["variant_top3_recall"],
        "stage_verification_rows": len(simulator_verification["stage_results"]),
        "calibration_samples": len(calibration_samples),
        "variant_observations": len(experiment_results.get("fastvlm_variant_observations", [])),
        "calibrated_workload_comparisons": sum(
            1
            for row in experiment_results.get("workload_comparisons", [])
            if row.get("comparison_type") == "calibrated_stage_composed_from_measured_lanes"
        ),
        "fully_calibrated_selected_manifests": sum(
            1
            for row in scored_workloads
            if isinstance(row, dict) and row.get("estimate", {}).get("fully_calibrated") is True
        ),
        "selected_manifest_fallbacks": sum(
            1 for row in scored_workloads if isinstance(row, dict) and row.get("fallback_reason")
        ),
        "autoresearch_loops": len(ledger["loops"]),
        "measurement_required_loops": measurement_required_loops,
        "interval_loops": len(interval_schedule["loops"]),
        "selected_manifests": {
            row["workload_id"]: row["selected_manifest_id"] for row in scored_workloads
        },
        "live_device_status": (
            str(device_execution_report.get("status")) if device_execution_report else "not_run"
        ),
        "live_device_workload_count": (
            len(device_execution_report.get("workloads", [])) if device_execution_report else 0
        ),
        "live_device_stage_probe_count": (
            len(device_execution_report.get("stage_probes", [])) if device_execution_report else 0
        ),
        "live_device_quality_case_count": (
            len(device_execution_report.get("quality_suite", {}).get("cases", []))
            if device_execution_report
            else 0
        ),
        "live_device_gqa_case_count": (
            len(device_execution_report.get("gqa_slice", {}).get("cases", []))
            if device_execution_report
            else 0
        ),
        "live_device_gqa_study_case_count": (
            len(device_execution_report.get("gqa_study", {}).get("cases", []))
            if device_execution_report
            else 0
        ),
        "live_device_holdout_status": (
            str(device_holdout_report.get("status")) if device_holdout_report else "not_run"
        ),
        "live_device_holdout_run_count": (
            int(device_holdout_report.get("repeat_count", 0)) if device_holdout_report else 0
        ),
        "live_device_holdout_pass_count": (
            int(device_holdout_report.get("pass_count", 0)) if device_holdout_report else 0
        ),
        "live_device_holdout_quality_case_count": (
            int(device_holdout_report.get("quality_suite", {}).get("case_count", 0))
            if device_holdout_report
            else 0
        ),
        "live_device_holdout_gqa_case_count": (
            int(device_holdout_report.get("gqa_slice", {}).get("case_count", 0))
            if device_holdout_report
            else 0
        ),
        "live_device_holdout_gqa_study_case_count": (
            int(device_holdout_report.get("gqa_study", {}).get("case_count", 0))
            if device_holdout_report
            else 0
        ),
    }
    (output_dir / "status.json").write_text(
        json.dumps(status, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# KnobPilot End-to-End Status",
        "",
        f"- simulator status: `{status['simulator_status']}`",
        f"- acceptance status: `{status['acceptance_status']}`",
        f"- acceptance pass count: `{status['acceptance_pass_count']}`",
        f"- acceptance fail count: `{status['acceptance_fail_count']}`",
        f"- latency MAPE: `{status['latency_mape']}`",
        f"- memory MAPE: `{status['memory_mape']}`",
        f"- variant best-match rate: `{status['variant_best_match_rate']}`",
        f"- variant latency MAPE: `{status['variant_latency_mape']}`",
        f"- variant top-3 recall: `{status['variant_top3_recall']}`",
        f"- stage verification rows: `{status['stage_verification_rows']}`",
        f"- calibration samples: `{status['calibration_samples']}`",
        f"- variant observations: `{status['variant_observations']}`",
        f"- calibrated workload comparisons: `{status['calibrated_workload_comparisons']}`",
        f"- fully calibrated selected manifests: `{status['fully_calibrated_selected_manifests']}`",
        f"- selected manifest fallbacks: `{status['selected_manifest_fallbacks']}`",
        f"- autoresearch loops: `{status['autoresearch_loops']}`",
        f"- measurement-required loops: `{status['measurement_required_loops']}`",
        f"- interval loops: `{status['interval_loops']}`",
        f"- live device status: `{status['live_device_status']}`",
        f"- live device workload count: `{status['live_device_workload_count']}`",
        f"- live device stage probe count: `{status['live_device_stage_probe_count']}`",
        f"- live device quality case count: `{status['live_device_quality_case_count']}`",
        f"- live device GQA case count: `{status['live_device_gqa_case_count']}`",
        f"- live device GQA study case count: `{status['live_device_gqa_study_case_count']}`",
        f"- live device holdout status: `{status['live_device_holdout_status']}`",
        f"- live device holdout run count: `{status['live_device_holdout_run_count']}`",
        f"- live device holdout pass count: `{status['live_device_holdout_pass_count']}`",
        f"- live device holdout quality case count: `{status['live_device_holdout_quality_case_count']}`",
        f"- live device holdout GQA case count: `{status['live_device_holdout_gqa_case_count']}`",
        f"- live device holdout GQA study case count: `{status['live_device_holdout_gqa_study_case_count']}`",
        "",
        "## Selected Workload Plans",
        "",
    ]
    for workload_id, manifest_id in status["selected_manifests"].items():
        lines.append(f"- `{workload_id}`: `{manifest_id}`")
    (output_dir / "status.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    default_bundle_dir = args.output_dir / "default_bundle"
    measured_bundle_dir = args.output_dir / "measured_bundle"

    runner_cmd = (
        list(args.runner_cmd)
        if args.runner_cmd
        else [sys.executable, str(SCRIPT_DIR / "repo_seeded_autoresearch_backend.py")]
    )

    _run(
        [
            sys.executable,
            str(SCRIPT_DIR / "build_knobpilot_bundle.py"),
            "--output-dir",
            str(default_bundle_dir),
        ]
    )
    _run(
        [
            sys.executable,
            str(SCRIPT_DIR / "build_knobpilot_measured_bundle.py"),
            "--output-dir",
            str(measured_bundle_dir),
        ]
    )

    seed = _load_json(measured_bundle_dir / "autoresearch_seed.json")
    assert isinstance(seed, dict)

    _run(
        [
            sys.executable,
            str(SCRIPT_DIR / "run_knobpilot_autoresearch.py"),
            "--current-claim",
            str(seed["current_claim"]),
            "--architecture-summary",
            str(seed["architecture_summary"]),
            "--backend-matrix-json",
            str(measured_bundle_dir / "backend_matrix.json"),
            "--experiment-results-json",
            str(measured_bundle_dir / "experiment_results.json"),
            "--simulator-error-json",
            str(measured_bundle_dir / "simulator_error.json"),
            "--open-problems-json",
            str(measured_bundle_dir / "open_problems.json"),
            "--output-json",
            str(measured_bundle_dir / "autoresearch_ledger.json"),
            "--runner-cmd",
            *runner_cmd,
            "--min-loops",
            str(args.min_loops),
            "--max-loops",
            str(args.max_loops),
        ]
    )
    _run(
        [
            sys.executable,
            str(SCRIPT_DIR / "run_knobpilot_interval_autoresearch.py"),
            "--seed-json",
            str(measured_bundle_dir / "autoresearch_seed.json"),
            "--output-json",
            str(measured_bundle_dir / "autoresearch_interval_schedule.json"),
            "--runner-cmd",
            *runner_cmd,
            "--interval-minutes",
            str(args.interval_minutes),
            "--time-mode",
            "simulate",
            "--min-loops",
            str(args.min_loops),
            "--max-loops",
            str(args.max_loops),
            "--start-time",
            args.start_time,
        ]
    )

    simulator_verification = _load_json(measured_bundle_dir / "simulator_verification.json")
    measured_acceptance = _load_json(measured_bundle_dir / "acceptance_report.json")
    ledger = _load_json(measured_bundle_dir / "autoresearch_ledger.json")
    interval_schedule = _load_json(measured_bundle_dir / "autoresearch_interval_schedule.json")
    scored_workloads = _load_json(measured_bundle_dir / "scored_workloads.json")
    assert isinstance(simulator_verification, dict)
    assert isinstance(measured_acceptance, dict)
    assert isinstance(ledger, dict)
    assert isinstance(interval_schedule, dict)
    assert isinstance(scored_workloads, list)
    device_execution_report = None
    device_holdout_report = None
    selected_manifests: list[object] = []
    if args.run_live_device or args.run_live_device_holdout:
        candidate_registry = {
            manifest.manifest_id: manifest
            for manifests in build_quality_bounded_candidate_manifests().values()
            for manifest in manifests
        }
        selected_manifests = [
            candidate_registry[str(row["selected_manifest_id"])] for row in scored_workloads
        ]
    if args.run_live_device:
        live_output_dir = args.output_dir / "live_device"
        device_execution_report = run_live_device_workloads(
            manifests=selected_manifests,
            output_dir=live_output_dir,
            image_host_path=args.live_image_path,
            app_apk_path=args.app_apk_path,
            test_apk_path=args.test_apk_path,
        )
    if args.run_live_device_holdout:
        live_holdout_output_dir = args.output_dir / "live_device_holdout"
        device_holdout_report = run_live_device_holdout(
            manifests=selected_manifests,
            output_dir=live_holdout_output_dir,
            repeat_count=args.live_repeat_count,
            cooldown_seconds=args.live_cooldown_seconds,
            image_host_path=args.live_image_path,
            app_apk_path=args.app_apk_path,
            test_apk_path=args.test_apk_path,
        )
    end_to_end_acceptance = build_end_to_end_acceptance_report(
        measured_report=acceptance_report_from_dict(measured_acceptance),
        ledger=ledger,
        interval_schedule=interval_schedule,
        device_execution_report=device_execution_report,
        device_holdout_report=device_holdout_report,
    )
    write_acceptance_report(end_to_end_acceptance, args.output_dir)

    _write_status(
        output_dir=args.output_dir,
        simulator_verification=simulator_verification,
        acceptance_report=end_to_end_acceptance.to_dict(),
        ledger=ledger,
        interval_schedule=interval_schedule,
        scored_workloads=scored_workloads,
        measured_bundle_dir=measured_bundle_dir,
        device_execution_report=device_execution_report,
        device_holdout_report=device_holdout_report,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
