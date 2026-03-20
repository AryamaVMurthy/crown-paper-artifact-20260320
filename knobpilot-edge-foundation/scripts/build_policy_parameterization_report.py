#!/usr/bin/env python3
"""Summarize the exact deployed CROWN policy parameterization and calibration surfaces."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import statistics
import sys
import time
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.ingest import build_repo_measured_context
from executor.manifests import RuntimeStateSnapshot
from executor.workloads import build_live_scheduler_candidate_manifests
from scheduler.planner import ResidentSetCacheScheduler
from scheduler.profile_gate import load_npu_combo_bank, load_phase_ownership_bank, load_sparse_controller_bank
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog
from simulator.model import HybridSimulator


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--planner-overhead-rounds", type=int, default=40)
    return parser.parse_args(argv)


def _build_scheduler(*, repo_root: Path) -> ResidentSetCacheScheduler:
    measured_context = build_repo_measured_context(repo_root)
    registry = build_default_registry()
    catalog = build_default_catalog(registry)
    simulator = HybridSimulator()
    simulator.fit(measured_context.calibration_samples)
    return ResidentSetCacheScheduler(
        registry=registry,
        catalog=catalog,
        simulator=simulator,
        repo_root=repo_root,
    )


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        raise ValueError("percentile requires at least one value")
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * pct
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _measure_planner_overhead(*, repo_root: Path, rounds: int) -> dict[str, Any]:
    scheduler = _build_scheduler(repo_root=repo_root)
    candidates = build_live_scheduler_candidate_manifests()
    runtime_state = RuntimeStateSnapshot(
        queue_depth=1,
        thermal_headroom=0.8,
        memory_headroom_mb=2048.0,
    )
    by_workload: dict[str, dict[str, float]] = {}
    all_samples: list[float] = []
    for workload_id, manifests in candidates.items():
        samples_ms: list[float] = []
        for _ in range(rounds):
            start = time.perf_counter()
            scheduler.choose(manifests=manifests, runtime_state=runtime_state)
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            samples_ms.append(elapsed_ms)
            all_samples.append(elapsed_ms)
        by_workload[workload_id] = {
            "manifest_count": len(manifests),
            "round_count": rounds,
            "p50_ms": round(_percentile(samples_ms, 0.50), 6),
            "p95_ms": round(_percentile(samples_ms, 0.95), 6),
            "max_ms": round(max(samples_ms), 6),
        }
    return {
        "by_workload": by_workload,
        "overall": {
            "workload_count": len(by_workload),
            "round_count": rounds,
            "sample_count": len(all_samples),
            "p50_ms": round(_percentile(all_samples, 0.50), 6),
            "p95_ms": round(_percentile(all_samples, 0.95), 6),
            "max_ms": round(max(all_samples), 6),
        },
    }


def build_summary(*, repo_root: Path, planner_overhead_rounds: int = 40) -> dict[str, Any]:
    measured_context = build_repo_measured_context(repo_root)
    scheduler = _build_scheduler(repo_root=repo_root)
    sparse_bank = load_sparse_controller_bank(repo_root=repo_root)
    phase_bank = load_phase_ownership_bank(repo_root=repo_root)
    npu_combo_bank = load_npu_combo_bank(repo_root=repo_root)

    headline_rows = []
    for key, backend_family in sorted(phase_bank.winner_backend_family_by_workload_state.items()):
        headline_rows.append(
            {
                "key": list(key),
                "winner_backend_family": backend_family,
                "winner_manifest_id": phase_bank.winner_manifest_id_by_workload_state[key],
                "ownership_class": phase_bank.ownership_class_by_workload_state[key],
                "headline_speedup": round(phase_bank.headline_speedup_by_workload_state[key], 6),
            }
        )

    combo_rows = []
    for stage_id in sorted(npu_combo_bank.best_combo_by_stage):
        best_mode, best_vtcm_size_mb = npu_combo_bank.best_combo_by_stage[stage_id]
        baseline_mode, baseline_vtcm_size_mb = npu_combo_bank.baseline_combo_by_stage[stage_id]
        combo_rows.append(
            {
                "stage_id": stage_id,
                "row_count": npu_combo_bank.row_count_by_stage[stage_id],
                "baseline_combo": {
                    "htp_mode": baseline_mode,
                    "vtcm_size_mb": baseline_vtcm_size_mb,
                },
                "best_combo": {
                    "htp_mode": best_mode,
                    "vtcm_size_mb": best_vtcm_size_mb,
                },
                "best_speedup_vs_baseline": round(npu_combo_bank.best_speedup_by_stage[stage_id], 6),
                "report_path": npu_combo_bank.report_path_by_stage[stage_id],
            }
        )

    planner_overhead = _measure_planner_overhead(repo_root=repo_root, rounds=planner_overhead_rounds)
    summary = {
        "status": "pass",
        "repo_root": str(repo_root),
        "calibration": {
            "sample_count": len(measured_context.calibration_samples),
            "simulator_error_report": measured_context.simulator_error_report,
            "open_problems": list(measured_context.open_problems),
        },
        "planner_objective": {
            "formula": "objective_ms = base_total_latency_ms - profile_benefit_ms - future_cache_benefit_ms + memory_pressure_cost_ms",
            "source": "scheduler.planner.ResidentSetCacheScheduler._objective_for_manifest",
            "terms": {
                "base_total_latency_ms": "HybridSimulator total latency estimate before scheduler-side benefits.",
                "profile_benefit_ms": "Measured thread/cache/HTP/VTCM benefit selected from the retained curve banks.",
                "future_cache_benefit_ms": "Predicted reuse benefit from keeping a stage resident across upcoming requests.",
                "memory_pressure_cost_ms": "Projected cost of resident-memory overflow under the current memory headroom.",
            },
            "memory_penalty_per_mb": round(float(scheduler.memory_penalty_per_mb), 6),
        },
        "resident_decision": {
            "source": "scheduler.planner.ResidentSetCacheScheduler._resident_decision",
            "rules": [
                "reuse_density = matching_upcoming_stage_occurrences / len(upcoming_stage_ids)",
                "horizon_factor = 1 / (1 + next_reuse_index)",
                "future_cache_benefit_ms = warm_value_ms * reuse_density * horizon_factor",
                "future_cache_benefit_ms += min(bounded_slack_ms, warm_value_ms) * 0.05",
                "lease_decay_factor = max(0.25, 1 / (1 + lease_age_ms / max(25.0, warm_value_ms)))",
                "queue_repeat_bonus_ms = warm_value_ms * queue_repeat_density * 0.05",
                "memory_pressure_cost_ms = overflow_mb * memory_penalty_per_mb",
                "queue_pressure_cost_ms = max(0, queue_depth - 1) * 5.0",
                "thermal_pressure_cost_ms = max(0, 1 - thermal_headroom) * 40.0",
                "age_pressure_cost_ms = max(0, lease_age_ms - max(25.0, warm_value_ms * 0.1)) * 0.02",
                "lease_margin_ms = future_cache_benefit_ms - (memory_pressure_cost_ms + queue_pressure_cost_ms + thermal_pressure_cost_ms + age_pressure_cost_ms)",
                "keep_resident = stage_is_preservable and lease_margin_ms > 0",
                "lease_action = evict if not keep_resident; hold if lease_age_ms <= max(25.0, warm_value_ms * 0.1); renew otherwise",
            ],
        },
        "preload_gate": {
            "source": "scheduler.planner.ResidentSetCacheScheduler._plan_resident_preloads",
            "defaults": {
                "preload_min_queue_depth": 0,
                "preload_min_thermal_headroom": 0.0,
                "preload_min_net_benefit_ms": 0.0,
            },
            "hard_gate": {
                "high_queue_low_thermal": "queue_depth >= 3 and thermal_headroom < 0.55",
            },
            "benefit_rule": "net_benefit_ms = stage_warm_value_ms * reuse_density * repeat_horizon_discount * lease_decay_factor - memory_cost_ms",
        },
        "resident_window_controller": {
            "source": "scheduler.resident_window_controller.ResidentWindowController.recommend",
            "rules": [
                "pressure_cost_ms = max(0, queue_depth - 1) * 5.0 + max(0, 1 - thermal_headroom) * 40.0 + overflow_mb * 0.02",
                "lease_margin_ms = abs(preloaded_warm_total_with_preload_latency_ms - cold_then_warm_total_latency_ms)",
                "lease_action = evict if pressure_cost_ms > lease_margin_ms or lease_age_ms > max(25.0, request_count * 50.0); open for cold_then_warm; renew otherwise",
            ],
        },
        "state_regimes": [
            {"regime": "cold_cache", "rule": "default regime when no warm_cache or warm_resident state is present."},
            {"regime": "warm_cache", "rule": "any tracked warm stage carries warm_cache state."},
            {"regime": "warm_resident", "rule": "any tracked warm stage carries warm_resident state."},
            {"regime": "true_reset", "rule": "runtime_state.is_stream_reset is set."},
        ],
        "sparse_profile_gate": {
            "sparse_profile_ids": list(sparse_bank.sparse_profile_ids),
            "full_profile_family_count": sparse_bank.full_profile_family_count,
            "sparse_profile_family_count": sparse_bank.sparse_profile_family_count,
            "profile_family_reduction_ratio": sparse_bank.profile_family_reduction_ratio,
            "exact_winner_match_rate": sparse_bank.exact_winner_match_rate,
        },
        "phase_ownership_bank": {
            "row_count": phase_bank.row_count,
            "headline_rows": headline_rows,
        },
        "npu_combo_bank": {
            "rows": combo_rows,
        },
        "planner_overhead": planner_overhead,
    }
    return summary


def _report_lines(summary: dict[str, Any]) -> list[str]:
    lines = [
        "# CROWN Policy Instantiation and Parameterization",
        "",
        f"- calibration samples: `{summary['calibration']['sample_count']}`",
        f"- planner objective: `{summary['planner_objective']['formula']}`",
        f"- fitted memory penalty per MB: `{summary['planner_objective']['memory_penalty_per_mb']}`",
        f"- sparse family reduction: `{summary['sparse_profile_gate']['full_profile_family_count']}` -> `{summary['sparse_profile_gate']['sparse_profile_family_count']}`",
        f"- exact winner match rate: `{summary['sparse_profile_gate']['exact_winner_match_rate']}`",
        f"- planner p50 overhead: `{summary['planner_overhead']['overall']['p50_ms']}` ms",
        f"- planner p95 overhead: `{summary['planner_overhead']['overall']['p95_ms']}` ms",
        "",
        "## Objective Terms",
        "",
    ]
    for term, description in summary["planner_objective"]["terms"].items():
        lines.append(f"- `{term}`: {description}")
    lines.extend([
        "",
        "## Resident Decision Rules",
        "",
    ])
    for rule in summary["resident_decision"]["rules"]:
        lines.append(f"- `{rule}`")
    lines.extend([
        "",
        "## Preload Gate",
        "",
        f"- defaults: queue depth `{summary['preload_gate']['defaults']['preload_min_queue_depth']}`, thermal headroom `{summary['preload_gate']['defaults']['preload_min_thermal_headroom']}`, net benefit `{summary['preload_gate']['defaults']['preload_min_net_benefit_ms']}` ms",
        f"- hard suppression: `{summary['preload_gate']['hard_gate']['high_queue_low_thermal']}`",
        f"- benefit rule: `{summary['preload_gate']['benefit_rule']}`",
        "",
        "## Planner Overhead",
        "",
        "| workload | manifests | p50 ms | p95 ms | max ms |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for workload_id, row in summary["planner_overhead"]["by_workload"].items():
        lines.append(
            f"| {workload_id} | {row['manifest_count']} | {row['p50_ms']} | {row['p95_ms']} | {row['max_ms']} |"
        )
    lines.extend([
        "",
        "## Phase Ownership Rows",
        "",
        "| workload / regime | backend family | manifest | speedup |",
        "| --- | --- | --- | ---: |",
    ])
    for row in summary["phase_ownership_bank"]["headline_rows"]:
        lines.append(
            f"| {' / '.join(row['key'])} | {row['winner_backend_family']} | {row['winner_manifest_id']} | {row['headline_speedup']} |"
        )
    lines.extend([
        "",
        "## NPU Combo Bank",
        "",
        "| stage | baseline combo | best combo | best speedup |",
        "| --- | --- | --- | ---: |",
    ])
    for row in summary["npu_combo_bank"]["rows"]:
        lines.append(
            f"| {row['stage_id']} | {row['baseline_combo']['htp_mode']}+{row['baseline_combo']['vtcm_size_mb']} MB | "
            f"{row['best_combo']['htp_mode']}+{row['best_combo']['vtcm_size_mb']} MB | {row['best_speedup_vs_baseline']} |"
        )
    return lines


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    summary = build_summary(repo_root=args.repo_root, planner_overhead_rounds=args.planner_overhead_rounds)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "report.md").write_text(
        "\n".join(_report_lines(summary)) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
