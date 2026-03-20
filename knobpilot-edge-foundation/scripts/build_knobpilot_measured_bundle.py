#!/usr/bin/env python3
"""Emit a measured KnobPilot-Edge bundle grounded in repo artifacts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.acceptance import build_measured_bundle_acceptance_report, write_acceptance_report
from eval.ingest import build_repo_measured_context
from eval.reporting import build_before_after_comparison
from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot, StageExecutionSpec
from executor.workloads import (
    build_default_workload_manifests,
    build_quality_bounded_candidate_manifests,
)
from scheduler.planner import SupportAwareScheduler
from simulator.model import HybridSimulator
from simulator.verification import (
    build_scheduler_robustness_report,
    build_simulator_verification_report,
)
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args()


def _sample_to_dict(sample: object) -> dict[str, object]:
    return {
        "stage_id": sample.stage_id,
        "variant_id": sample.variant_id,
        "backend": sample.backend,
        "measurement_kind": sample.measurement_kind,
        "latency_ms": sample.latency_ms,
        "peak_memory_mb": sample.peak_memory_mb,
        "transfer_mb": sample.transfer_mb,
        "quality_score": sample.quality_score,
        "cold_load_penalty_ms": sample.cold_load_penalty_ms,
        "source": sample.source,
    }


def _manifest_to_dict(manifest: BenchmarkRunManifest) -> dict[str, object]:
    return {
        "manifest_id": manifest.manifest_id,
        "workload_id": manifest.workload_id,
        "dataset_slice": manifest.dataset_slice,
        "seed": manifest.seed,
        "warmup_runs": manifest.warmup_runs,
        "measured_runs": manifest.measured_runs,
        "metadata": manifest.metadata,
        "stages": [
            {"stage_id": stage.stage_id, "variant_id": stage.variant_id}
            for stage in manifest.stages
        ],
    }


def _estimate_to_dict(estimate: object) -> dict[str, object]:
    return {
        "total_latency_ms": estimate.total_latency_ms,
        "peak_memory_mb": estimate.peak_memory_mb,
        "total_transfer_mb": estimate.total_transfer_mb,
        "quality_score": estimate.quality_score,
        "fully_calibrated": estimate.fully_calibrated,
        "uncalibrated_stage_ids": list(estimate.uncalibrated_stage_ids),
        "evidence_sources": list(estimate.evidence_sources),
        "stages": [
            {
                "stage_id": stage.stage_id,
                "variant_id": stage.variant_id,
                "backend": stage.backend,
                "latency_ms": stage.latency_ms,
                "peak_memory_mb": stage.peak_memory_mb,
                "transfer_mb": stage.transfer_mb,
                "quality_score": stage.quality_score,
                "cold_load_penalty_ms": stage.cold_load_penalty_ms,
                "kv_cache_mb": stage.kv_cache_mb,
                "calibration_source": stage.calibration_source,
                "provenance_kind": stage.provenance_kind,
            }
            for stage in estimate.stage_estimates
        ],
    }


def _estimate_provenance(estimate: object) -> dict[str, object]:
    sources = sorted(
        {
            str(stage.calibration_source)
            for stage in estimate.stage_estimates
            if stage.calibration_source is not None
        }
    )
    uncalibrated_stage_ids = [
        str(stage.stage_id)
        for stage in estimate.stage_estimates
        if stage.calibration_source is None
    ]
    all_stages_calibrated = not uncalibrated_stage_ids
    return {
        "all_stages_calibrated": all_stages_calibrated,
        "evidence_sources": sources,
        "uncalibrated_stage_ids": uncalibrated_stage_ids,
        "comparison_type": (
            "calibrated_stage_composed_from_measured_lanes"
            if all_stages_calibrated
            else "simulator_estimated_with_analytic_fallbacks"
        ),
    }


def _emit_report(
    *,
    output_dir: Path,
    default_workloads: list[BenchmarkRunManifest],
    scored_workloads: list[dict[str, object]],
    comparisons: list[dict[str, object]],
    measured_context: object,
    simulator_verification: object,
) -> None:
    lines = [
        "# KnobPilot Measured Bundle",
        "",
        "## Coverage",
        "",
        f"- calibration samples: {len(measured_context.calibration_samples)}",
        f"- FastVLM variant observations: {len(measured_context.experiment_results.get('fastvlm_variant_observations', []))}",
        f"- open problems: {len(measured_context.open_problems)}",
        f"- simulator verification status: {simulator_verification.status}",
        f"- simulator latency MAPE: {simulator_verification.latency_mape}",
        f"- simulator variant latency MAPE: {simulator_verification.variant_latency_mape}",
        f"- simulator top-3 variant recall: {simulator_verification.variant_top3_recall}",
        f"- stage verification rows: {len(simulator_verification.stage_results)}",
        "",
        "## Default Workloads",
        "",
    ]
    for manifest in default_workloads:
        lines.append(
            f"- {manifest.workload_id}: "
            + ", ".join(f"{stage.stage_id}@{stage.variant_id}" for stage in manifest.stages)
        )
    lines.extend(["", "## Workload Comparisons", ""])
    for comparison in comparisons:
        lines.append(
            f"- {comparison['workload_id']}: {comparison['baseline_label']} -> {comparison['candidate_label']} "
            f"speedup {comparison['latency_speedup']:.3f}x, "
            f"quality delta {comparison['quality_delta']:.4f}, "
            f"memory delta {comparison['memory_delta_mb']:.4f} MB"
        )
    lines.extend(["", "## Scored Workloads", ""])
    for scored in scored_workloads:
        lines.append(
            f"- {scored['workload_id']}: selected {scored['selected_manifest_id']} "
            f"score={scored['score']:.4f} latency={scored['estimate']['total_latency_ms']:.4f} ms"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    html_lines = [
        "<!doctype html>",
        "<html lang=\"en\">",
        "<head>",
        "  <meta charset=\"utf-8\">",
        "  <title>KnobPilot Measured Bundle</title>",
        "  <style>",
        "    body { font-family: sans-serif; margin: 2rem; line-height: 1.4; }",
        "    table { border-collapse: collapse; width: 100%; margin-bottom: 1.5rem; }",
        "    th, td { border: 1px solid #ccc; padding: 0.5rem; text-align: left; }",
        "    th { background: #f2f2f2; }",
        "    code { background: #f7f7f7; padding: 0.1rem 0.25rem; }",
        "  </style>",
        "</head>",
        "<body>",
        "  <h1>KnobPilot Measured Bundle</h1>",
        f"  <p>Calibration samples: <strong>{len(measured_context.calibration_samples)}</strong></p>",
        f"  <p>FastVLM variant observations: <strong>{len(measured_context.experiment_results.get('fastvlm_variant_observations', []))}</strong></p>",
        f"  <p>Open problems: <strong>{len(measured_context.open_problems)}</strong></p>",
        f"  <p>Stage verification rows: <strong>{len(simulator_verification.stage_results)}</strong></p>",
        f"  <p>Variant latency MAPE: <strong>{simulator_verification.variant_latency_mape}</strong></p>",
        f"  <p>Variant top-3 recall: <strong>{simulator_verification.variant_top3_recall}</strong></p>",
        "  <h2>Default Workloads</h2>",
        "  <ul>",
    ]
    for manifest in default_workloads:
        html_lines.append(
            "    <li><code>"
            + manifest.workload_id
            + "</code>: "
            + ", ".join(
                f"<code>{stage.stage_id}@{stage.variant_id}</code>" for stage in manifest.stages
            )
            + "</li>"
        )
    html_lines.extend(
        [
            "  </ul>",
            "  <h2>Workload Comparisons</h2>",
            "  <table>",
            "    <thead><tr><th>Workload</th><th>Baseline</th><th>Candidate</th><th>Latency speedup</th><th>Quality delta</th><th>Memory delta MB</th></tr></thead>",
            "    <tbody>",
        ]
    )
    for comparison in comparisons:
        html_lines.append(
            "      <tr>"
            f"<td><code>{comparison['workload_id']}</code></td>"
            f"<td><code>{comparison['baseline_label']}</code></td>"
            f"<td><code>{comparison['candidate_label']}</code></td>"
            f"<td>{comparison['latency_speedup']:.3f}x</td>"
            f"<td>{comparison['quality_delta']:.4f}</td>"
            f"<td>{comparison['memory_delta_mb']:.4f}</td>"
            "</tr>"
        )
    html_lines.extend(
        [
            "    </tbody>",
            "  </table>",
            "  <h2>Scored Workloads</h2>",
            "  <table>",
            "    <thead><tr><th>Workload</th><th>Selected manifest</th><th>Score</th><th>Latency ms</th></tr></thead>",
            "    <tbody>",
        ]
    )
    for scored in scored_workloads:
        html_lines.append(
            "      <tr>"
            f"<td><code>{scored['workload_id']}</code></td>"
            f"<td><code>{scored['selected_manifest_id']}</code></td>"
            f"<td>{scored['score']:.4f}</td>"
            f"<td>{scored['estimate']['total_latency_ms']:.4f}</td>"
            "</tr>"
        )
    html_lines.extend(["    </tbody>", "  </table>", "</body>", "</html>"])
    (output_dir / "report.html").write_text("\n".join(html_lines) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    measured_context = build_repo_measured_context(REPO_ROOT)
    registry = build_default_registry()
    catalog = build_default_catalog(registry)
    default_workloads = build_default_workload_manifests()
    candidate_manifests = build_quality_bounded_candidate_manifests()
    simulator_verification = build_simulator_verification_report(
        registry=registry,
        catalog=catalog,
        calibration_samples=measured_context.calibration_samples,
        experiment_results=measured_context.experiment_results,
    )
    scheduler_robustness = build_scheduler_robustness_report(
        registry=registry,
        catalog=catalog,
        calibration_samples=measured_context.calibration_samples,
    )
    simulator = HybridSimulator()
    simulator.fit(measured_context.calibration_samples)
    scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)
    runtime_state = RuntimeStateSnapshot(queue_depth=0, thermal_headroom=1.0, hot_stage_ids=())

    scored_workloads: list[dict[str, object]] = []
    workload_comparisons: list[dict[str, object]] = []
    for workload_id, manifests in candidate_manifests.items():
        baseline = manifests[0]
        baseline.validate(registry=registry, catalog=catalog)
        baseline_estimate = simulator.estimate_plan(
            manifest=baseline,
            registry=registry,
            catalog=catalog,
            runtime_state=runtime_state,
        )
        decision = scheduler.choose(manifests=manifests, runtime_state=runtime_state)
        selected_manifest = next(
            manifest for manifest in manifests if manifest.manifest_id == decision.selected_manifest_id
        )
        comparison = build_before_after_comparison(
            baseline={
                "label": baseline.manifest_id,
                "total_latency_ms": baseline_estimate.total_latency_ms,
                "peak_memory_mb": baseline_estimate.peak_memory_mb,
                "quality_score": baseline_estimate.quality_score,
                "failure_count": 0,
            },
            candidate={
                "label": selected_manifest.manifest_id,
                "total_latency_ms": decision.estimate.total_latency_ms,
                "peak_memory_mb": decision.estimate.peak_memory_mb,
                "quality_score": decision.estimate.quality_score,
                "failure_count": 0,
            },
        )
        baseline_provenance = _estimate_provenance(baseline_estimate)
        candidate_provenance = _estimate_provenance(decision.estimate)
        comparison["workload_id"] = workload_id
        comparison["comparison_type"] = (
            "calibrated_stage_composed_from_measured_lanes"
            if baseline_provenance["all_stages_calibrated"]
            and candidate_provenance["all_stages_calibrated"]
            else "simulator_estimated_with_analytic_fallbacks"
        )
        comparison["evidence_sources"] = sorted(
            set(baseline_provenance["evidence_sources"]) | set(candidate_provenance["evidence_sources"])
        )
        comparison["uncalibrated_stage_ids"] = sorted(
            set(baseline_provenance["uncalibrated_stage_ids"])
            | set(candidate_provenance["uncalibrated_stage_ids"])
        )
        workload_comparisons.append(comparison)
        scored_workloads.append(
            {
                "workload_id": workload_id,
                "selected_manifest_id": decision.selected_manifest_id,
                "score": decision.score,
                "ranking": list(decision.ranking),
                "fallback_reason": decision.fallback_reason,
                "estimate": _estimate_to_dict(decision.estimate),
                "provenance": candidate_provenance,
            }
        )

    experiment_results = {
        **measured_context.experiment_results,
        "best_scheduler_gain": max(
            comparison["latency_speedup"] for comparison in workload_comparisons
        ),
        "workload_comparisons": workload_comparisons,
        "robustness_scenarios": scheduler_robustness.to_dict()["scenarios"],
    }
    acceptance_report = build_measured_bundle_acceptance_report(
        calibration_samples=measured_context.calibration_samples,
        backend_matrix=measured_context.backend_matrix,
        experiment_results=experiment_results,
        simulator_verification=simulator_verification,
        scored_workloads=scored_workloads,
        comparisons=workload_comparisons,
    )
    autoresearch_seed = {
        "current_claim": (
            "We build a support-aware heterogeneous runtime for multimodal agent pipelines "
            "on LiteRT/QNN, using measured stage-lane evidence plus a calibrated simulator "
            "to optimize placement and knob choices under strict support constraints."
        ),
        "architecture_summary": (
            "Measured KnobPilot-Edge bundle generated from verified CPU/NPU/GPU reports, "
            "WhisperKit logs, and FastVLM budget/controller studies."
        ),
        "backend_matrix": measured_context.backend_matrix,
        "experiment_results": experiment_results,
        "simulator_error_report": simulator_verification.to_dict(),
        "open_problems": list(measured_context.open_problems),
        "min_autoresearch_loops": 25,
    }

    (args.output_dir / "calibration_samples.json").write_text(
        json.dumps(
            [_sample_to_dict(sample) for sample in measured_context.calibration_samples],
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "backend_matrix.json").write_text(
        json.dumps(measured_context.backend_matrix, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "experiment_results.json").write_text(
        json.dumps(experiment_results, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "simulator_error.json").write_text(
        json.dumps(simulator_verification.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "simulator_verification.json").write_text(
        json.dumps(
            {
                **simulator_verification.to_dict(),
                "robustness_scenarios": scheduler_robustness.to_dict()["scenarios"],
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "open_problems.json").write_text(
        json.dumps(list(measured_context.open_problems), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "scored_workloads.json").write_text(
        json.dumps(scored_workloads, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "workload_comparisons.json").write_text(
        json.dumps(workload_comparisons, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "autoresearch_seed.json").write_text(
        json.dumps(autoresearch_seed, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "default_workloads.json").write_text(
        json.dumps(
            [_manifest_to_dict(manifest) for manifest in default_workloads],
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    _emit_report(
        output_dir=args.output_dir,
        default_workloads=default_workloads,
        scored_workloads=scored_workloads,
        comparisons=workload_comparisons,
        measured_context=measured_context,
        simulator_verification=simulator_verification,
    )
    verification_html = [
        "<!doctype html>",
        "<html lang=\"en\">",
        "<head><meta charset=\"utf-8\"><title>Simulator Verification</title></head>",
        "<body>",
        "  <h1>Simulator Verification</h1>",
        f"  <p>Status: <strong>{simulator_verification.status}</strong></p>",
        f"  <p>Latency MAPE: <strong>{simulator_verification.latency_mape}</strong></p>",
        f"  <p>Memory MAPE: <strong>{simulator_verification.memory_mape}</strong></p>",
        f"  <p>Variant latency MAPE: <strong>{simulator_verification.variant_latency_mape}</strong></p>",
        f"  <p>Variant top-3 recall: <strong>{simulator_verification.variant_top3_recall}</strong></p>",
        f"  <p>Blocking reason: {simulator_verification.blocking_reason}</p>",
        "  <h2>Scheduler Robustness Scenarios</h2>",
        "  <ul>",
    ]
    for scenario in scheduler_robustness.scenarios:
        verification_html.append(
            f"    <li><code>{scenario.scenario_id}</code>: "
            + ", ".join(
                f"{decision['workload_id']} -> {decision['selected_manifest_id']}"
                for decision in scenario.decisions
            )
            + "</li>"
        )
    verification_html.extend(["  </ul>", "</body>", "</html>"])
    (args.output_dir / "simulator_verification.html").write_text(
        "\n".join(verification_html) + "\n",
        encoding="utf-8",
    )
    write_acceptance_report(acceptance_report, args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
