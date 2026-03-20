"""Live device scheduler-vs-static baseline evaluation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from eval.ingest import build_repo_measured_context
from executor.device_workloads import run_manifest_pipeline
from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot
from scheduler.planner import SupportAwareScheduler
from simulator.model import HybridSimulator
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


REPO_ROOT = Path(__file__).resolve().parents[1]


def _build_scheduler(*, repo_root: Path = REPO_ROOT) -> SupportAwareScheduler:
    measured_context = build_repo_measured_context(repo_root)
    registry = build_default_registry()
    catalog = build_default_catalog(registry)
    simulator = HybridSimulator()
    simulator.fit(measured_context.calibration_samples)
    return SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)


def _candidate_row(
    *,
    manifest: BenchmarkRunManifest,
    measured_latency_ms: float,
    scheduler: SupportAwareScheduler,
    runtime_state: RuntimeStateSnapshot,
    selected_manifest_id: str,
    measured_best_manifest_id: str,
    ranking_scores: dict[str, float],
    selected_estimate: Any,
) -> dict[str, Any]:
    estimate_plan = getattr(getattr(scheduler, "simulator", None), "estimate_plan", None)
    estimate = None
    if callable(estimate_plan):
        estimate = estimate_plan(
            manifest=manifest,
            registry=scheduler.registry,
            catalog=scheduler.catalog,
            runtime_state=runtime_state,
        )
    elif manifest.manifest_id == selected_manifest_id:
        estimate = selected_estimate
    return {
        "manifest_id": manifest.manifest_id,
        "policy": str(manifest.metadata.get("policy", "unlabelled")),
        "stage_ids": [stage.stage_id for stage in manifest.stages],
        "predicted_latency_ms": estimate.total_latency_ms if estimate is not None else None,
        "predicted_peak_memory_mb": estimate.peak_memory_mb if estimate is not None else None,
        "predicted_transfer_mb": estimate.total_transfer_mb if estimate is not None else None,
        "predicted_quality_score": estimate.quality_score if estimate is not None else None,
        "predicted_fully_calibrated": estimate.fully_calibrated if estimate is not None else None,
        "predicted_evidence_sources": list(estimate.evidence_sources) if estimate is not None else [],
        "measured_latency_ms": measured_latency_ms,
        "selected_by_scheduler": manifest.manifest_id == selected_manifest_id,
        "measured_best": manifest.manifest_id == measured_best_manifest_id,
        "ranking_score": ranking_scores.get(manifest.manifest_id),
    }


def _write_report(*, output_dir: Path, report: dict[str, Any]) -> None:
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Live Scheduler vs Static Baselines",
        "",
        f"- status: `{report['status']}`",
        f"- workload count: `{report['workload_count']}`",
        f"- runtime state: `{report['runtime_state']}`",
        "",
    ]
    for workload in report["workloads"]:
        lines.extend(
            [
                f"## {workload['workload_id']}",
                "",
                f"- scheduler selected manifest: `{workload['scheduler_selected_manifest_id']}`",
                f"- measured best manifest: `{workload['measured_best_manifest_id']}`",
                f"- scheduler regret ms: `{workload['scheduler_regret_ms']}`",
                f"- scheduler prediction error ms: `{workload['scheduler_prediction_error_ms']}`",
                f"- selected bundle kind: `{workload['selected_bundle_kind']}`",
                f"- planned preloads: `{workload['planned_preloads']}`",
                f"- predicted warm set after: `{workload['predicted_warm_stage_ids_after']}`",
                "",
                "### Candidates",
                "",
            ]
        )
        for candidate in workload["candidates"]:
            lines.append(
                f"- `{candidate['manifest_id']}` policy=`{candidate['policy']}` "
                f"predicted_ms=`{candidate['predicted_latency_ms']}` "
                f"measured_ms=`{candidate['measured_latency_ms']}` "
                f"selected=`{candidate['selected_by_scheduler']}` "
                f"best=`{candidate['measured_best']}`"
            )
        static_baselines = workload.get("static_baselines", {})
        if static_baselines:
            lines.extend(["", "### Static Baselines", ""])
            for baseline_id, baseline in sorted(static_baselines.items()):
                lines.append(
                    f"- `{baseline_id}`: manifest=`{baseline['manifest_id']}` "
                    f"latency_ms=`{baseline['latency_ms']}` "
                    f"speedup_vs_scheduler=`{baseline['speedup_vs_scheduler']}`"
                )
        lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def evaluate_live_scheduler_baselines(
    *,
    candidate_manifests: dict[str, list[BenchmarkRunManifest]],
    output_dir: Path,
    runtime_state: RuntimeStateSnapshot,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    logs_root = output_dir / "logs"
    logs_root.mkdir(parents=True, exist_ok=True)

    scheduler = _build_scheduler()
    workload_rows: list[dict[str, Any]] = []

    for workload_id, manifests in sorted(candidate_manifests.items()):
        if not manifests:
            raise ValueError(f"No candidate manifests provided for workload {workload_id!r}")
        decision = scheduler.choose(manifests=manifests, runtime_state=runtime_state)
        ranking_scores = {manifest_id: score for manifest_id, score in decision.ranking}

        measured_results = {}
        for manifest in manifests:
            measured_results[manifest.manifest_id] = run_manifest_pipeline(
                manifest=manifest,
                logs_dir=logs_root / workload_id / manifest.manifest_id,
                image_host_path=image_host_path,
                app_apk_path=app_apk_path,
                test_apk_path=test_apk_path,
            )

        failing = [
            result.manifest_id
            for result in measured_results.values()
            if result.status != "pass"
        ]
        if failing:
            raise RuntimeError(
                f"Live scheduler baseline evaluation saw failing candidate manifests for workload "
                f"{workload_id!r}: {', '.join(sorted(failing))}"
            )

        measured_best = min(
            measured_results.values(),
            key=lambda result: result.total_latency_ms,
        )
        selected_result = measured_results[decision.selected_manifest_id]
        scheduler_prediction_error_ms = abs(
            decision.estimate.total_latency_ms - selected_result.total_latency_ms
        )
        scheduler_regret_ms = selected_result.total_latency_ms - measured_best.total_latency_ms

        candidate_rows = [
            _candidate_row(
                manifest=manifest,
                measured_latency_ms=measured_results[manifest.manifest_id].total_latency_ms,
                scheduler=scheduler,
                runtime_state=runtime_state,
                selected_manifest_id=decision.selected_manifest_id,
                measured_best_manifest_id=measured_best.manifest_id,
                ranking_scores=ranking_scores,
                selected_estimate=decision.estimate,
            )
            for manifest in manifests
        ]
        static_baselines = {}
        for manifest in manifests:
            policy = str(manifest.metadata.get("policy", ""))
            if not policy.startswith("static"):
                continue
            baseline_result = measured_results[manifest.manifest_id]
            static_baselines[policy] = {
                "manifest_id": manifest.manifest_id,
                "latency_ms": baseline_result.total_latency_ms,
                "speedup_vs_scheduler": baseline_result.total_latency_ms
                / selected_result.total_latency_ms,
            }

        workload_rows.append(
            {
                "workload_id": workload_id,
                "scheduler_selected_manifest_id": decision.selected_manifest_id,
                "measured_best_manifest_id": measured_best.manifest_id,
                "scheduler_regret_ms": scheduler_regret_ms,
                "scheduler_prediction_error_ms": scheduler_prediction_error_ms,
                "scheduler_score": decision.score,
                "scheduler_fallback_reason": decision.fallback_reason,
                "selected_bundle_kind": decision.selected_bundle_kind,
                "planned_preloads": list(decision.planned_preloads),
                "planned_evictions": list(decision.planned_evictions),
                "predicted_warm_stage_ids_after": list(decision.predicted_warm_stage_ids_after),
                "selected_estimate": {
                    "total_latency_ms": decision.estimate.total_latency_ms,
                    "peak_memory_mb": decision.estimate.peak_memory_mb,
                    "total_transfer_mb": decision.estimate.total_transfer_mb,
                    "quality_score": decision.estimate.quality_score,
                    "fully_calibrated": decision.estimate.fully_calibrated,
                    "evidence_sources": list(decision.estimate.evidence_sources),
                },
                "static_baselines": static_baselines,
                "candidates": candidate_rows,
            }
        )

    report = {
        "status": "pass",
        "workload_count": len(workload_rows),
        "runtime_state": {
            "queue_depth": runtime_state.queue_depth,
            "thermal_headroom": runtime_state.thermal_headroom,
            "hot_stage_ids": list(runtime_state.hot_stage_ids),
            "effective_hot_stage_ids": list(runtime_state.effective_hot_stage_ids()),
            "upcoming_stage_ids": list(runtime_state.upcoming_stage_ids),
            "mode": runtime_state.mode,
        },
        "workloads": workload_rows,
    }
    _write_report(output_dir=output_dir, report=report)
    return report
