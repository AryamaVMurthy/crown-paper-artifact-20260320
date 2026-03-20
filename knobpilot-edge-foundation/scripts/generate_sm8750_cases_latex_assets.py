#!/usr/bin/env python3
"""Generate LaTeX-ready CSV assets for the SM8750 CASES paper draft."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import re


REPO_ROOT = Path(__file__).resolve().parents[1]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    return parser.parse_args(argv)


def parse_fastvlm_budget_rows(report_path: Path) -> list[dict[str, float | int]]:
    text = report_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"^\|\s*(?P<budget>\d+)\s*\|\s*(?P<ttft>[0-9.]+)\s*\|\s*(?P<prefill>[0-9,]+)\s*\|\s*"
        r"(?P<prefill_tps>[0-9.]+)\s*\|\s*(?P<decode_tps>[0-9.]+)\s*\|$",
        re.MULTILINE,
    )
    rows: list[dict[str, float | int]] = []
    for match in pattern.finditer(text):
        rows.append(
            {
                "budget": int(match.group("budget")),
                "ttft_ms": float(match.group("ttft")),
                "prefill_latency_us": float(match.group("prefill").replace(",", "")),
                "prefill_tok_s": float(match.group("prefill_tps")),
                "decode_tok_s": float(match.group("decode_tps")),
            }
        )
    if not rows:
        raise ValueError(f"Failed to parse FastVLM budget rows from {report_path}")
    return rows


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _baseline_row(report_path: Path, *, baseline_label_override: str | None = None) -> dict[str, object]:
    payload = _load_json(report_path)
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object at {report_path}")
    workloads = payload.get("workloads")
    if not isinstance(workloads, list) or len(workloads) != 1:
        raise ValueError(f"Expected one workload in {report_path}")
    workload = workloads[0]
    workload_id = workload["workload_id"]
    selected_manifest_id = workload["scheduler_selected_manifest_id"]
    selected_latency_ms = next(
        candidate["measured_latency_ms"]
        for candidate in workload["candidates"]
        if candidate["manifest_id"] == selected_manifest_id
    )
    static_baselines = workload.get("static_baselines", {})
    if static_baselines:
        if baseline_label_override is not None:
            baseline_key = baseline_label_override
        else:
            baseline_key = next(iter(static_baselines))
        baseline = static_baselines[baseline_key]
        baseline_label = baseline_key
        baseline_latency_ms = baseline["latency_ms"]
        speedup_vs_baseline = baseline["speedup_vs_scheduler"]
    else:
        alternatives = [
            candidate
            for candidate in workload["candidates"]
            if candidate["manifest_id"] != selected_manifest_id
        ]
        if not alternatives:
            raise ValueError(f"No baseline alternatives available in {report_path}")
        baseline = min(alternatives, key=lambda candidate: candidate["measured_latency_ms"])
        baseline_label = "best_alternative"
        baseline_latency_ms = baseline["measured_latency_ms"]
        speedup_vs_baseline = baseline_latency_ms / selected_latency_ms
    return {
        "workload_id": workload_id,
        "scheduler_manifest": selected_manifest_id,
        "scheduler_latency_ms": selected_latency_ms,
        "baseline_label": baseline_label,
        "baseline_latency_ms": baseline_latency_ms,
        "speedup_vs_baseline": speedup_vs_baseline,
        "prediction_error_ms": workload["scheduler_prediction_error_ms"],
        "regret_ms": workload["scheduler_regret_ms"],
        "predicted_latency_ms": workload["selected_estimate"]["total_latency_ms"],
        "abs_error_pct": 100.0 * workload["scheduler_prediction_error_ms"] / selected_latency_ms,
    }


def _mean_stream_total(policy: dict[str, object]) -> float:
    total_latency = policy["total_latency_ms"]
    if isinstance(total_latency, dict):
        return float(total_latency["mean"])
    return float(total_latency)


def _mean_stream_regret(policy: dict[str, object]) -> float:
    total_regret = policy["total_regret_ms"]
    if isinstance(total_regret, dict):
        return float(total_regret["mean"])
    return float(total_regret)


def _load_stream_policies(report_path: Path) -> list[dict[str, object]]:
    payload = _load_json(report_path)
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object at {report_path}")
    policies = payload.get("policies")
    if not isinstance(policies, list):
        raise ValueError(f"Expected policies list at {report_path}")
    rows: list[dict[str, object]] = []
    for policy in policies:
        rows.append(
            {
                "policy_id": policy["policy_id"],
                "status": policy["status"],
                "cache_aware": policy.get("cache_aware", False),
                "total_latency_ms": _mean_stream_total(policy),
                "total_regret_ms": _mean_stream_regret(policy),
                "failure_reason": policy.get("failure_reason"),
            }
        )
    return rows


def generate_assets(*, output_dir: Path, repo_root: Path = REPO_ROOT) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    reports_dir = repo_root / "docs" / "reports"
    retained = _load_json(reports_dir / "retained_benchmark_inventory_20260317" / "report.json")
    if not isinstance(retained, dict):
        raise ValueError("retained_benchmark_inventory report.json must be an object")

    budget_rows = parse_fastvlm_budget_rows(reports_dir / "2026-03-08-fastvlm-budget-sweep.md")
    _write_csv(output_dir / "fastvlm_budget_tradeoff.csv", budget_rows)

    workload_payload = _load_json(
        reports_dir / "knobpilot_measured_bundle_20260316" / "workload_comparisons.json"
    )
    if not isinstance(workload_payload, list):
        raise ValueError("workload_comparisons.json must be a list")
    workload_rows = [
        {
            "workload_id": row["workload_id"],
            "baseline_label": row["baseline_label"],
            "baseline_latency_ms": row["baseline_latency_ms"],
            "candidate_label": row["candidate_label"],
            "candidate_latency_ms": row["candidate_latency_ms"],
            "latency_speedup": row["latency_speedup"],
        }
        for row in workload_payload
    ]
    _write_csv(output_dir / "knobpilot_workload_comparisons.csv", workload_rows)

    baseline_rows = [
        _baseline_row(reports_dir / "live_scheduler_baselines_vlm_20260316" / "report.json"),
        _baseline_row(reports_dir / "live_scheduler_baselines_voice_small_20260316" / "report.json"),
        _baseline_row(reports_dir / "live_scheduler_baselines_rag_mixed_20260316" / "report.json"),
    ]
    _write_csv(output_dir / "workload_scheduler_results.csv", baseline_rows)
    _write_csv(
        output_dir / "selected_prediction_errors.csv",
        [
            {
                "workload_id": row["workload_id"],
                "predicted_latency_ms": row["predicted_latency_ms"],
                "measured_latency_ms": row["scheduler_latency_ms"],
                "abs_error_ms": row["prediction_error_ms"],
                "abs_error_pct": row["abs_error_pct"],
            }
            for row in baseline_rows
        ],
    )
    measured_lookup = {row["workload_id"]: row["latency_speedup"] for row in workload_rows}
    _write_csv(
        output_dir / "measured_vs_live_speedups.csv",
        [
            {
                "workload_id": row["workload_id"],
                "measured_bundle_speedup": measured_lookup[row["workload_id"]],
                "live_speedup": row["speedup_vs_baseline"],
            }
            for row in baseline_rows
        ],
    )

    scheduler_report_path = reports_dir / retained["scheduler"]["report_path"].removeprefix("docs/reports/")
    live_scheduler_rows = _load_stream_policies(scheduler_report_path)
    _write_csv(output_dir / "live_scheduler_policies.csv", live_scheduler_rows)
    _write_csv(
        output_dir / "stream_policies_pass_only.csv",
        [
            {
                "policy_id": row["policy_id"],
                "total_latency_ms": row["total_latency_ms"],
                "total_regret_ms": row["total_regret_ms"],
            }
            for row in live_scheduler_rows
            if row["status"] == "pass"
        ],
    )
    _write_csv(
        output_dir / "stream_policy_failures.csv",
        [
            {
                "policy_id": row["policy_id"],
                "status": row["status"],
                "total_latency_ms": row["total_latency_ms"],
                "failure": row["failure_reason"] or "",
            }
            for row in live_scheduler_rows
            if row["status"] != "pass"
        ],
    )

    warm_payload = _load_json(reports_dir / "fastvlm_warm_state_study_20260316" / "report.json")
    reset_payload = _load_json(reports_dir / "fastvlm_reset_state_study_20260316" / "report.json")
    if not isinstance(warm_payload, dict) or not isinstance(reset_payload, dict):
        raise ValueError("Warm/reset study reports must be JSON objects")
    state_rows: list[dict[str, object]] = []
    for manifest_id, row in warm_payload["summary"]["manifests"].items():
        state_rows.append(
            {
                "state": "warm",
                "manifest_id": manifest_id,
                "backend": row["backend"],
                "latency_ms": row["warm_total_latency_ms"],
            }
        )
        state_rows.append(
            {
                "state": "cold",
                "manifest_id": manifest_id,
                "backend": row["backend"],
                "latency_ms": row["cold_total_latency_ms"],
            }
        )
    for manifest_id, row in reset_payload["summary"]["manifests"].items():
        state_rows.append(
            {
                "state": "true_reset",
                "manifest_id": manifest_id,
                "backend": row["backend"],
                "latency_ms": row["mean_total_latency_ms"],
            }
        )
    _write_csv(output_dir / "fastvlm_state_comparison.csv", state_rows)

    cache_runs = retained["cache_preload"]["cache_runs"]
    preload_modes = retained["cache_preload"]["preload_modes"]
    _write_csv(
        output_dir / "cache_state_speedups.csv",
        [
            {
                "stage_id": row["stage_id"],
                "best_speedup_vs_baseline": row["best_speedup_vs_baseline"],
                "warm_vs_cold_speedup": row["warm_vs_cold_speedup"],
                "status": row["status"],
            }
            for row in cache_runs
            if row["status"] == "pass"
        ],
    )
    gemma1b_knob_inventory = _load_json(
        reports_dir / "gemma1b_knob_inventory_20260317" / "report.json"
    )
    if not isinstance(gemma1b_knob_inventory, dict):
        raise ValueError("gemma1b_knob_inventory report.json must be an object")
    gemma1b_summary_rows = gemma1b_knob_inventory["summary"]
    if not isinstance(gemma1b_summary_rows, list):
        raise ValueError("gemma1b_knob_inventory summary must be a list")
    gemma1b_lookup = {row["category"]: row for row in gemma1b_summary_rows}
    _write_csv(
        output_dir / "knob_speedups.csv",
        [
            {"knob": "FastVLM budget (256->96)", "speedup": 2.7736},
            {
                "knob": "Gemma1B CPU cache",
                "speedup": gemma1b_lookup["cpu_cache"]["best_speedup_vs_baseline"],
            },
            {
                "knob": "Gemma1B CPU threads",
                "speedup": gemma1b_lookup["cpu_threads"]["best_speedup_vs_baseline"],
            },
            {
                "knob": "Gemma1B NPU VTCM",
                "speedup": gemma1b_lookup["npu_vtcm"]["best_speedup_vs_baseline"],
            },
            {
                "knob": "Gemma1B NPU cache",
                "speedup": gemma1b_lookup["npu_cache"]["best_speedup_vs_baseline"],
            },
            {
                "knob": "Gemma1B NPU HVX",
                "speedup": gemma1b_lookup["npu_hvx"]["best_speedup_vs_baseline"],
            },
        ],
    )
    preload_by_workload: dict[str, dict[str, dict[str, object]]] = {}
    for row in preload_modes:
        preload_by_workload.setdefault(row["workload_id"], {})[row["mode"]] = row
    preload_rows = []
    for workload_id in sorted(preload_by_workload):
        modes = preload_by_workload[workload_id]
        no_preload = modes["no_preload"]
        smart_preload = modes["smart_preload"]
        preload_rows.append(
            {
                "workload_id": workload_id,
                "no_preload_first_ms": no_preload["first_request_latency_ms"],
                "smart_preload_first_ms": smart_preload["first_request_latency_ms"],
                "first_request_speedup": (
                    no_preload["first_request_latency_ms"] / smart_preload["first_request_latency_ms"]
                ),
                "no_preload_followup_ms": no_preload["followup_request_latency_ms"],
                "smart_preload_followup_ms": smart_preload["followup_request_latency_ms"],
            }
        )
    _write_csv(output_dir / "preload_first_request_latencies.csv", preload_rows)

    resident_surface_payload = _load_json(
        reports_dir / "gemma1b_cpu_service_optimization_surface_20260317" / "surface.json"
    )
    if not isinstance(resident_surface_payload, dict):
        raise ValueError("gemma1b_cpu_service_optimization_surface surface.json must be an object")
    resident_surface_rows = resident_surface_payload.get("rows")
    if not isinstance(resident_surface_rows, list):
        raise ValueError("gemma1b_cpu_service_optimization_surface rows must be a list")
    _write_csv(
        output_dir / "resident_window_speedups.csv",
        [
            {
                "request_count": row["request_count"],
                "num_cpu_threads": row["num_cpu_threads"] if row["num_cpu_threads"] is not None else "",
                "cold_then_warm_speedup": row["cold_then_warm_speedup_vs_nocache"],
                "preload_inclusive_speedup": row["preloaded_warm_speedup_vs_nocache_including_preload"],
                "warm_only_speedup": row["preloaded_warm_speedup_vs_nocache_measured_only"],
            }
            for row in resident_surface_rows
        ],
    )

    backend_win_region_payload = _load_json(
        reports_dir / "backend_win_region_20260318" / "report.json"
    )
    if not isinstance(backend_win_region_payload, dict):
        raise ValueError("backend_win_region report.json must be an object")
    backend_win_region_rows = backend_win_region_payload.get("rows")
    if not isinstance(backend_win_region_rows, list):
        raise ValueError("backend_win_region rows must be a list")
    _write_csv(output_dir / "backend_win_regions.csv", backend_win_region_rows)

    robustness_payload = _load_json(
        reports_dir / "reset_thermal_robustness_20260318" / "report.json"
    )
    if not isinstance(robustness_payload, dict):
        raise ValueError("reset_thermal_robustness report.json must be an object")
    robustness_rows = robustness_payload.get("rows")
    if not isinstance(robustness_rows, list):
        raise ValueError("reset_thermal_robustness rows must be a list")
    _write_csv(output_dir / "state_robustness_summary.csv", robustness_rows)

    repeated_state_payload = _load_json(
        reports_dir / "repeated_backend_state_20260318" / "report.json"
    )
    if not isinstance(repeated_state_payload, dict):
        raise ValueError("repeated_backend_state report.json must be an object")
    repeated_state_rows = repeated_state_payload.get("rows")
    if not isinstance(repeated_state_rows, list):
        raise ValueError("repeated_backend_state rows must be a list")
    _write_csv(output_dir / "repeated_backend_state.csv", repeated_state_rows)

    mixed_stream_pressure_payload = _load_json(
        reports_dir / "mixed_stream_pressure_20260318" / "report.json"
    )
    if not isinstance(mixed_stream_pressure_payload, dict):
        raise ValueError("mixed_stream_pressure report.json must be an object")
    mixed_stream_pressure_rows = mixed_stream_pressure_payload.get("rows")
    if not isinstance(mixed_stream_pressure_rows, list):
        raise ValueError("mixed_stream_pressure rows must be a list")
    _write_csv(output_dir / "mixed_stream_pressure.csv", mixed_stream_pressure_rows)

    scheduler_ablation_payload = _load_json(
        reports_dir / "scheduler_ablation_20260318" / "report.json"
    )
    if not isinstance(scheduler_ablation_payload, dict):
        raise ValueError("scheduler_ablation report.json must be an object")
    scheduler_ablation_rows = scheduler_ablation_payload.get("rows")
    if not isinstance(scheduler_ablation_rows, list):
        raise ValueError("scheduler_ablation rows must be a list")
    _write_csv(output_dir / "scheduler_ablation.csv", scheduler_ablation_rows)

    stream_drift_payload = _load_json(
        reports_dir / "stream_drift_20260318" / "report.json"
    )
    if not isinstance(stream_drift_payload, dict):
        raise ValueError("stream_drift report.json must be an object")
    stream_drift_rows = stream_drift_payload.get("rows")
    if not isinstance(stream_drift_rows, list):
        raise ValueError("stream_drift rows must be a list")
    _write_csv(output_dir / "stream_drift.csv", stream_drift_rows)

    npu_pressure_payload = _load_json(
        reports_dir / "npu_pressure_20260318" / "report.json"
    )
    if not isinstance(npu_pressure_payload, dict):
        raise ValueError("npu_pressure report.json must be an object")
    npu_pressure_rows = npu_pressure_payload.get("rows")
    if not isinstance(npu_pressure_rows, list):
        raise ValueError("npu_pressure rows must be a list")
    _write_csv(output_dir / "npu_pressure.csv", npu_pressure_rows)

    simulator_decomposition_payload = _load_json(
        reports_dir / "simulator_error_decomposition_20260318" / "report.json"
    )
    if not isinstance(simulator_decomposition_payload, dict):
        raise ValueError("simulator_error_decomposition report.json must be an object")
    simulator_stage_groups = simulator_decomposition_payload.get("stage_groups")
    if not isinstance(simulator_stage_groups, list):
        raise ValueError("simulator_error_decomposition stage_groups must be a list")
    _write_csv(output_dir / "simulator_error_stage_groups.csv", simulator_stage_groups)

    resident_drift_payload = _load_json(
        reports_dir / "resident_window_drift_20260318" / "report.json"
    )
    if not isinstance(resident_drift_payload, dict):
        raise ValueError("resident_window_drift report.json must be an object")
    resident_drift_rows = resident_drift_payload.get("rows")
    if not isinstance(resident_drift_rows, list):
        raise ValueError("resident_window_drift rows must be a list")
    _write_csv(output_dir / "resident_window_drift.csv", resident_drift_rows)

    ownership_payload = _load_json(
        reports_dir / "heterogeneous_stage_ownership_20260318" / "report.json"
    )
    if not isinstance(ownership_payload, dict):
        raise ValueError("heterogeneous_stage_ownership report.json must be an object")
    ownership_summary = ownership_payload.get("summary_by_workload")
    if not isinstance(ownership_summary, dict):
        raise ValueError("heterogeneous_stage_ownership summary_by_workload must be an object")
    ownership_rows = [
        {
            "workload_id": workload_id,
            "best_manifest_id": row["best_manifest_id"],
            "best_measured_latency_ms": row["best_measured_latency_ms"],
            "best_backend_pattern": row["best_backend_pattern"],
            "ownership_class": row["ownership_class"],
        }
        for workload_id, row in sorted(ownership_summary.items())
    ]
    _write_csv(output_dir / "heterogeneous_ownership_summary.csv", ownership_rows)

    decomposition_payload = _load_json(
        reports_dir / "heterogeneous_stage_decomposition_20260318" / "report.json"
    )
    if not isinstance(decomposition_payload, dict):
        raise ValueError("heterogeneous_stage_decomposition report.json must be an object")
    decomposition_rows = decomposition_payload.get("rows")
    if not isinstance(decomposition_rows, list):
        raise ValueError("heterogeneous_stage_decomposition rows must be a list")
    _write_csv(
        output_dir / "heterogeneous_decomposition.csv",
        [
            {
                "workload_id": row["workload_id"],
                "manifest_id": row["manifest_id"],
                "backend_pattern": row["backend_pattern"],
                "ownership_class": row["ownership_class"],
                "stage_count": row["stage_count"],
                "primary_latency_ms": row["primary_latency_ms"],
                "validation_latency_ms": row["validation_latency_ms"],
                "validation_share_pct": row["validation_share_pct"],
                "total_latency_ms": row["total_latency_ms"],
                "predicted_transfer_mb": row["predicted_transfer_mb"],
            }
            for row in decomposition_rows
        ],
    )

    manifest = {
        "files": [
            "cache_state_speedups.csv",
            "backend_win_regions.csv",
            "fastvlm_budget_tradeoff.csv",
            "fastvlm_state_comparison.csv",
            "heterogeneous_decomposition.csv",
            "heterogeneous_ownership_summary.csv",
            "knob_speedups.csv",
            "knobpilot_workload_comparisons.csv",
            "live_scheduler_policies.csv",
            "measured_vs_live_speedups.csv",
            "mixed_stream_pressure.csv",
            "preload_first_request_latencies.csv",
            "repeated_backend_state.csv",
            "resident_window_drift.csv",
            "resident_window_speedups.csv",
            "scheduler_ablation.csv",
            "selected_prediction_errors.csv",
            "simulator_error_stage_groups.csv",
            "state_robustness_summary.csv",
            "stream_drift.csv",
            "stream_policies_pass_only.csv",
            "stream_policy_failures.csv",
            "npu_pressure.csv",
            "workload_scheduler_results.csv",
            "manifest.json",
        ]
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    generate_assets(output_dir=args.output_dir, repo_root=args.repo_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
