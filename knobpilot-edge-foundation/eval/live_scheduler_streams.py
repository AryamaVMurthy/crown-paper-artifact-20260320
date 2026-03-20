"""Sequential live-device scheduler stream evaluation."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
import json
from pathlib import Path
import time
from typing import Any

from eval.ingest import build_repo_measured_context
from executor.device_workloads import DeviceWorkloadResult, run_manifest_pipeline
from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot, WarmStageState
from scheduler.planner import ResidentSetCacheScheduler, SchedulerDecision, SupportAwareScheduler
from scripts.model_preload_controller import preload_manifests
from simulator.model import HybridSimulator
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


REPO_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class StreamRequest:
    step_id: str
    workload_id: str
    queue_depth: int = 1
    thermal_headroom: float = 0.8
    reset_hot_stage_ids: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class StreamPolicy:
    policy_id: str
    selection_mode: str
    candidate_manifests: dict[str, list[BenchmarkRunManifest]]
    cache_aware: bool = True
    static_manifest_ids: dict[str, str] = field(default_factory=dict)
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class InterleavedComparisonArm:
    arm_id: str
    policies: tuple[StreamPolicy, ...]
    scheduler: SupportAwareScheduler


def _build_scheduler(*, repo_root: Path = REPO_ROOT) -> SupportAwareScheduler:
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


def _ordered_union(existing: tuple[str, ...], additions: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    merged: list[str] = list(existing)
    for stage_id in additions:
        if stage_id not in merged:
            merged.append(stage_id)
    return tuple(merged)


def _merge_warm_stage_states(
    existing: tuple[WarmStageState, ...],
    warm_stage_ids: tuple[str, ...] | list[str],
    *,
    elapsed_ms: float = 0.0,
    reset: bool = False,
) -> tuple[WarmStageState, ...]:
    snapshot = RuntimeStateSnapshot(warm_stage_states=existing)
    return snapshot.advance_warm_stage_states(
        elapsed_ms=elapsed_ms,
        newly_warmed_stage_ids=tuple(warm_stage_ids),
        reset=reset,
    )


def _serialize_warm_stage_states(stage_states: tuple[WarmStageState, ...]) -> list[dict[str, Any]]:
    return [
        {
            "stage_id": stage_state.stage_id,
            "warm_state": stage_state.warm_state,
            "residency_age_ms": round(float(stage_state.residency_age_ms), 6),
            "memory_mb": stage_state.memory_mb,
        }
        for stage_state in stage_states
    ]


def _collect_upcoming_stage_ids(
    *,
    pending_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    candidate_manifests: dict[str, list[BenchmarkRunManifest]],
) -> tuple[str, ...]:
    stage_ids: list[str] = []
    for request in pending_requests:
        manifests = candidate_manifests.get(request.workload_id, [])
        for manifest in manifests:
            for stage in manifest.stages:
                if stage.stage_id not in stage_ids:
                    stage_ids.append(stage.stage_id)
    return tuple(stage_ids)


def _predict_future_selected_manifests(
    *,
    policy: StreamPolicy,
    pending_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    scheduler: SupportAwareScheduler,
    tracked_hot_stage_ids: tuple[str, ...],
    tracked_warm_stage_states: tuple[WarmStageState, ...],
) -> tuple[BenchmarkRunManifest, ...]:
    predicted_manifests: list[BenchmarkRunManifest] = []
    predicted_hot_stage_ids = tracked_hot_stage_ids if policy.cache_aware else ()
    predicted_warm_stage_states = tracked_warm_stage_states if policy.cache_aware else ()
    pending_requests_tuple = tuple(pending_requests)
    for request_index, request in enumerate(pending_requests_tuple):
        if request.reset_hot_stage_ids:
            predicted_hot_stage_ids = ()
            predicted_warm_stage_states = ()
        manifests = policy.candidate_manifests.get(request.workload_id, [])
        if not manifests:
            continue
        future_stage_ids = _collect_upcoming_stage_ids(
            pending_requests=pending_requests_tuple[request_index + 1 :],
            candidate_manifests=policy.candidate_manifests,
        )
        runtime_state = RuntimeStateSnapshot(
            queue_depth=request.queue_depth,
            thermal_headroom=request.thermal_headroom,
            hot_stage_ids=predicted_hot_stage_ids,
            warm_stage_states=predicted_warm_stage_states,
            upcoming_stage_ids=future_stage_ids,
            queue_workload_ids=tuple(
                future_request.workload_id
                for future_request in pending_requests_tuple[request_index + 1 :]
            ),
            bounded_slack_ms=50.0 if policy.cache_aware else 0.0,
            is_stream_reset=request.reset_hot_stage_ids and request_index > 0,
        )
        manifest, decision, _ = _select_manifest(
            policy=policy,
            manifests=manifests,
            runtime_state=runtime_state,
            scheduler=scheduler,
        )
        predicted_manifests.append(manifest)
        if decision is not None:
            selected_stage_ids = tuple(stage.stage_id for stage in manifest.stages)
            predicted_hot_stage_ids = decision.predicted_warm_stage_ids_after
            predicted_warm_stage_states = _merge_warm_stage_states(
                predicted_warm_stage_states,
                selected_stage_ids,
                elapsed_ms=float(decision.estimate.total_latency_ms),
                reset=False,
            )
        else:
            selected_stage_ids = tuple(stage.stage_id for stage in manifest.stages)
            predicted_hot_stage_ids = _ordered_union(predicted_hot_stage_ids, selected_stage_ids)
            predicted_warm_stage_states = _merge_warm_stage_states(
                predicted_warm_stage_states,
                selected_stage_ids,
                elapsed_ms=0.0,
            )
    return tuple(predicted_manifests)


def _select_preload_manifests(
    *,
    planned_stage_ids: tuple[str, ...] | list[str],
    predicted_future_manifests: tuple[BenchmarkRunManifest, ...] | list[BenchmarkRunManifest],
    pending_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    candidate_manifests: dict[str, list[BenchmarkRunManifest]],
) -> list[BenchmarkRunManifest]:
    selected_manifests: list[BenchmarkRunManifest] = []
    selected_manifest_ids: set[str] = set()
    for planned_stage_id in planned_stage_ids:
        matched_manifest: BenchmarkRunManifest | None = None
        matched_manifest = next(
            (
                manifest
                for manifest in predicted_future_manifests
                if any(stage.stage_id == planned_stage_id for stage in manifest.stages)
            ),
            None,
        )
        for request in pending_requests:
            if matched_manifest is not None:
                break
            manifests = candidate_manifests.get(request.workload_id, [])
            matched_manifest = next(
                (
                    manifest
                    for manifest in manifests
                    if any(stage.stage_id == planned_stage_id for stage in manifest.stages)
                ),
                None,
            )
            if matched_manifest is not None:
                break
        if matched_manifest is None:
            raise RuntimeError(
                f"Could not map planned preload stage {planned_stage_id!r} to any pending future manifest."
            )
        if matched_manifest.manifest_id not in selected_manifest_ids:
            selected_manifests.append(matched_manifest)
            selected_manifest_ids.add(matched_manifest.manifest_id)
    return selected_manifests


def _evaluate_preload_execution_plan(
    *,
    decision: SchedulerDecision,
    preload_manifests_to_run: list[BenchmarkRunManifest],
    scheduler: SupportAwareScheduler,
    policy: StreamPolicy,
    runtime_state: RuntimeStateSnapshot,
) -> tuple[list[BenchmarkRunManifest], list[str], str | None]:
    if "preload_cost_threshold_ratio" not in policy.metadata and "preload_min_warm_value_ms" not in policy.metadata:
        return list(preload_manifests_to_run), [], None
    threshold_ratio = float(policy.metadata.get("preload_cost_threshold_ratio", 1.0))
    min_warm_value_ms = float(policy.metadata.get("preload_min_warm_value_ms", 0.0))
    executed: list[BenchmarkRunManifest] = []
    skipped: list[str] = []
    skip_reasons: list[str] = []
    for manifest in preload_manifests_to_run:
        estimated_preload = scheduler.simulator.estimate_plan(
            manifest=manifest,
            registry=scheduler.registry,
            catalog=scheduler.catalog,
            runtime_state=runtime_state,
        )
        estimated_cost_ms = float(estimated_preload.total_latency_ms)
        warm_value_ms = max(
            (
                float(getattr(scheduler, "estimate_stage_warm_value_ms")(stage.stage_id))
                for stage in manifest.stages
            ),
            default=0.0,
        )
        if warm_value_ms < min_warm_value_ms:
            skipped.extend(stage.stage_id for stage in manifest.stages)
            skip_reasons.append(
                f"warm value {warm_value_ms:.3f}ms below minimum {min_warm_value_ms:.3f}ms for {manifest.manifest_id}"
            )
            continue
        if estimated_cost_ms > (warm_value_ms * threshold_ratio):
            skipped.extend(stage.stage_id for stage in manifest.stages)
            skip_reasons.append(
                f"cost exceeds warm value for {manifest.manifest_id}: estimated_cost_ms={estimated_cost_ms:.3f}, "
                f"warm_value_ms={warm_value_ms:.3f}, threshold_ratio={threshold_ratio:.3f}"
            )
            continue
        executed.append(manifest)
    skip_reason = "; ".join(skip_reasons) if skip_reasons else None
    return executed, skipped, skip_reason


def _find_manifest(manifests: list[BenchmarkRunManifest], manifest_id: str) -> BenchmarkRunManifest:
    for manifest in manifests:
        if manifest.manifest_id == manifest_id:
            return manifest
    raise ValueError(f"Manifest {manifest_id!r} not found in candidate set")


def _estimate_selected_manifest(
    *,
    scheduler: SupportAwareScheduler,
    manifest: BenchmarkRunManifest,
    runtime_state: RuntimeStateSnapshot,
) -> dict[str, Any]:
    estimate = scheduler.simulator.estimate_plan(
        manifest=manifest,
        registry=scheduler.registry,
        catalog=scheduler.catalog,
        runtime_state=runtime_state,
    )
    return {
        "total_latency_ms": estimate.total_latency_ms,
        "peak_memory_mb": estimate.peak_memory_mb,
        "total_transfer_mb": estimate.total_transfer_mb,
        "quality_score": estimate.quality_score,
        "fully_calibrated": estimate.fully_calibrated,
        "evidence_sources": list(estimate.evidence_sources),
    }


def _select_manifest(
    *,
    policy: StreamPolicy,
    manifests: list[BenchmarkRunManifest],
    runtime_state: RuntimeStateSnapshot,
    scheduler: SupportAwareScheduler,
) -> tuple[BenchmarkRunManifest, SchedulerDecision | None, dict[str, Any] | None]:
    if policy.selection_mode == "scheduler":
        decision = scheduler.choose(
            manifests=manifests,
            runtime_state=runtime_state,
            policy_metadata=policy.metadata,
        )
        manifest = _find_manifest(manifests, decision.selected_manifest_id)
        if decision.selected_manifest_metadata:
            merged_metadata = dict(manifest.metadata)
            for metadata_key, metadata_value in decision.selected_manifest_metadata.items():
                if (
                    isinstance(merged_metadata.get(metadata_key), dict)
                    and isinstance(metadata_value, dict)
                ):
                    merged_metadata[metadata_key] = {
                        **merged_metadata[metadata_key],
                        **metadata_value,
                    }
                else:
                    merged_metadata[metadata_key] = metadata_value
            manifest = replace(manifest, metadata=merged_metadata)
        estimate = {
            "total_latency_ms": decision.estimate.total_latency_ms,
            "peak_memory_mb": decision.estimate.peak_memory_mb,
            "total_transfer_mb": decision.estimate.total_transfer_mb,
            "quality_score": decision.estimate.quality_score,
            "fully_calibrated": decision.estimate.fully_calibrated,
            "evidence_sources": list(decision.estimate.evidence_sources),
        }
        return manifest, decision, estimate
    if policy.selection_mode == "static":
        manifest_id = policy.static_manifest_ids.get(manifests[0].workload_id)
        if manifest_id is None:
            raise ValueError(
                f"Static policy {policy.policy_id!r} is missing a manifest for workload "
                f"{manifests[0].workload_id!r}"
            )
        manifest = _find_manifest(manifests, manifest_id)
        return manifest, None, _estimate_selected_manifest(
            scheduler=scheduler,
            manifest=manifest,
            runtime_state=runtime_state,
        )
    raise ValueError(f"Unsupported stream policy selection mode: {policy.selection_mode!r}")


def _measure_oracle(
    *,
    manifests: list[BenchmarkRunManifest],
    logs_root: Path,
    image_host_path: Path | None,
    app_apk_path: Path | None,
    test_apk_path: Path | None,
    runtime_reset_stage_ids: tuple[str, ...] | None = None,
) -> dict[str, DeviceWorkloadResult]:
    measured: dict[str, DeviceWorkloadResult] = {}
    for manifest in manifests:
        measured[manifest.manifest_id] = _run_manifest_pipeline_safe(
            manifest=manifest,
            logs_dir=logs_root / manifest.manifest_id,
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
            runtime_reset_stage_ids=runtime_reset_stage_ids,
        )
    return measured


def _run_manifest_pipeline_safe(
    *,
    manifest: BenchmarkRunManifest,
    logs_dir: Path,
    image_host_path: Path | None,
    app_apk_path: Path | None,
    test_apk_path: Path | None,
    runtime_reset_stage_ids: tuple[str, ...] | None = None,
) -> DeviceWorkloadResult:
    try:
        return run_manifest_pipeline(
            manifest=manifest,
            logs_dir=logs_dir,
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
            runtime_reset_stage_ids=runtime_reset_stage_ids,
        )
    except RuntimeError as exc:
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="error",
            total_latency_ms=0.0,
            output_text="",
            stages=(),
            metadata={
                "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                "semantic_pass": False,
                "semantic_checks": [],
                "error": str(exc),
            },
        )


def _write_report(*, output_dir: Path, report: dict[str, Any]) -> None:
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Live Scheduler Streams",
        "",
        f"- status: `{report['status']}`",
        f"- policy count: `{report['policy_count']}`",
        f"- failing policy count: `{report['failing_policy_count']}`",
        f"- stream length: `{report['stream_length']}`",
        "",
    ]
    for policy in report["policies"]:
        lines.extend(
            [
                f"## {policy['policy_id']}",
                "",
                f"- status: `{policy['status']}`",
                f"- selection mode: `{policy['selection_mode']}`",
                f"- cache aware: `{policy['cache_aware']}`",
                f"- total latency ms: `{policy['total_latency_ms']}`",
                f"- total regret ms: `{policy['total_regret_ms']}`",
            ]
        )
        if policy.get("failure_reason"):
            lines.append(f"- failure reason: `{policy['failure_reason']}`")
        lines.extend(["", "### Steps", ""])
        for step in policy["steps"]:
            lines.append(
                f"- `{step['step_id']}` workload=`{step['workload_id']}` "
                f"selected=`{step['selected_manifest_id']}` "
                f"bundle=`{step['selected_bundle_kind']}` "
                f"status=`{step['status']}` "
                f"predicted_ms=`{step['predicted_latency_ms']}` "
                f"measured_ms=`{step['measured_latency_ms']}` "
                f"preload_ms=`{step['preload_total_latency_ms']}` "
                f"regret_ms=`{step['regret_ms']}` "
                f"hot_before=`{step['effective_hot_stage_ids_before']}` "
                f"hot_after=`{step['hot_stage_ids_after']}` "
                f"preloads=`{step['planned_preloads']}` "
                f"executed_preloads=`{step['executed_preloads']}` "
                f"skipped_preloads=`{step['skipped_preloads']}`"
            )
        lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _summarize_float_values(values: list[float]) -> dict[str, float] | None:
    if not values:
        return None
    return {
        "min": min(values),
        "max": max(values),
        "mean": sum(values) / len(values),
    }


def _aggregate_stream_step_rows(*, step_id: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    statuses = [str(row.get("status", "fail")) for row in rows]
    selected_manifest_ids = sorted(
        {
            str(row.get("selected_manifest_id"))
            for row in rows
            if row.get("selected_manifest_id") is not None
        }
    )
    oracle_best_manifest_ids = [
        str(row.get("oracle_best_manifest_id"))
        for row in rows
        if row.get("oracle_best_manifest_id") is not None
    ]
    oracle_best_manifest_counts = {
        manifest_id: oracle_best_manifest_ids.count(manifest_id)
        for manifest_id in sorted(set(oracle_best_manifest_ids))
    }
    oracle_flip_rows = [
        row
        for row in rows
        if row.get("oracle_best_manifest_id") is not None
        and row.get("selected_manifest_id") is not None
    ]
    oracle_flip_count = sum(
        str(row.get("oracle_best_manifest_id")) != str(row.get("selected_manifest_id"))
        for row in oracle_flip_rows
    )
    measured_latencies = [
        float(row.get("measured_latency_ms", 0.0))
        for row in rows
        if str(row.get("status", "fail")) == "pass"
    ]
    regrets = [
        float(row.get("regret_ms"))
        for row in rows
        if row.get("regret_ms") is not None
    ]
    prediction_errors = [
        float(row.get("prediction_error_ms"))
        for row in rows
        if row.get("prediction_error_ms") is not None
    ]
    return {
        "step_id": step_id,
        "workload_id": str(rows[0].get("workload_id", "")),
        "repeat_count": len(rows),
        "pass_count": sum(status == "pass" for status in statuses),
        "fail_count": sum(status != "pass" for status in statuses),
        "all_pass": all(status == "pass" for status in statuses),
        "selected_manifest_ids": selected_manifest_ids,
        "stable_selected_manifest": len(selected_manifest_ids) == 1,
        "oracle_best_manifest_counts": oracle_best_manifest_counts,
        "oracle_observation_count": len(oracle_flip_rows),
        "oracle_flip_count": oracle_flip_count,
        "oracle_flip_rate": (
            oracle_flip_count / len(oracle_flip_rows) if oracle_flip_rows else None
        ),
        "measured_latency_ms": _summarize_float_values(measured_latencies),
        "regret_ms": _summarize_float_values(regrets),
        "prediction_error_ms": _summarize_float_values(prediction_errors),
        "unique_errors": sorted(
            {
                str(row.get("error"))
                for row in rows
                if row.get("error")
            }
        ),
    }


def aggregate_live_scheduler_stream_reports(reports: list[dict[str, Any]]) -> dict[str, Any]:
    if not reports:
        raise ValueError("Cannot aggregate live scheduler stream reports: no reports were provided")

    run_rows: list[dict[str, Any]] = []
    policy_rows_by_id: dict[str, list[dict[str, Any]]] = {}

    for run_index, report in enumerate(reports, start=1):
        run_id = str(report.get("run_id") or f"run_{run_index:03d}")
        policy_rows = [row for row in report.get("policies", []) if isinstance(row, dict)]
        run_status = "pass" if all(str(row.get("status")) == "pass" for row in policy_rows) else "fail"
        run_rows.append(
            {
                "run_id": run_id,
                "status": run_status,
                "policy_count": len(policy_rows),
                "failing_policy_count": sum(
                    str(row.get("status")) != "pass" for row in policy_rows
                ),
            }
        )
        for policy_row in policy_rows:
            policy_id = str(policy_row.get("policy_id"))
            policy_rows_by_id.setdefault(policy_id, []).append(policy_row)

    aggregated_policy_rows: list[dict[str, Any]] = []
    for policy_id, rows in sorted(policy_rows_by_id.items()):
        statuses = [str(row.get("status", "fail")) for row in rows]
        total_latencies = [
            float(row.get("total_latency_ms", 0.0))
            for row in rows
            if str(row.get("status", "fail")) == "pass"
        ]
        total_regrets = [
            float(row.get("total_regret_ms", 0.0))
            for row in rows
            if str(row.get("status", "fail")) == "pass"
        ]
        step_rows_by_id: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            for step_row in row.get("steps", []):
                if not isinstance(step_row, dict):
                    continue
                step_id = str(step_row.get("step_id"))
                step_rows_by_id.setdefault(step_id, []).append(step_row)
        step_rows = [
            _aggregate_stream_step_rows(step_id=step_id, rows=step_group)
            for step_id, step_group in sorted(step_rows_by_id.items())
        ]
        oracle_flip_count = sum(int(step.get("oracle_flip_count", 0)) for step in step_rows)
        oracle_observation_count = sum(
            int(step.get("oracle_observation_count", 0)) for step in step_rows
        )
        aggregated_policy_rows.append(
            {
                "policy_id": policy_id,
                "selection_mode": str(rows[0].get("selection_mode", "")),
                "cache_aware": bool(rows[0].get("cache_aware", False)),
                "description": str(rows[0].get("description", "")),
                "repeat_count": len(rows),
                "pass_count": sum(status == "pass" for status in statuses),
                "fail_count": sum(status != "pass" for status in statuses),
                "all_pass": all(status == "pass" for status in statuses),
                "pass_rate": sum(status == "pass" for status in statuses) / len(rows),
                "total_latency_ms": _summarize_float_values(total_latencies),
                "total_regret_ms": _summarize_float_values(total_regrets),
                "failed_step_ids": sorted(
                    {
                        str(row.get("failed_step_id"))
                        for row in rows
                        if row.get("failed_step_id")
                    }
                ),
                "failure_reasons": sorted(
                    {
                        str(row.get("failure_reason"))
                        for row in rows
                        if row.get("failure_reason")
                    }
                ),
                "oracle_flip_count": oracle_flip_count,
                "oracle_observation_count": oracle_observation_count,
                "oracle_flip_rate": (
                    oracle_flip_count / oracle_observation_count
                    if oracle_observation_count
                    else None
                ),
                "steps": step_rows,
            }
        )

    return {
        "status": "pass" if all(row["status"] == "pass" for row in run_rows) else "fail",
        "repeat_count": len(run_rows),
        "pass_count": sum(row["status"] == "pass" for row in run_rows),
        "fail_count": sum(row["status"] != "pass" for row in run_rows),
        "policy_count": len(aggregated_policy_rows),
        "runs": run_rows,
        "policies": aggregated_policy_rows,
    }


def _write_holdout_report(*, output_dir: Path, report: dict[str, Any]) -> None:
    (output_dir / "holdout_report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Live Scheduler Stream Holdout",
        "",
        f"- status: `{report['status']}`",
        f"- repeat count: `{report['repeat_count']}`",
        f"- pass count: `{report['pass_count']}`",
        f"- fail count: `{report['fail_count']}`",
        f"- policy count: `{report['policy_count']}`",
        "",
    ]
    for policy in report["policies"]:
        lines.extend(
            [
                f"## {policy['policy_id']}",
                "",
                f"- pass count: `{policy['pass_count']}` / `{policy['repeat_count']}`",
                f"- fail count: `{policy['fail_count']}`",
                f"- oracle flip count: `{policy['oracle_flip_count']}` / `{policy['oracle_observation_count']}`",
                f"- oracle flip rate: `{policy['oracle_flip_rate']}`",
                f"- total latency ms: `{policy['total_latency_ms']}`",
                f"- total regret ms: `{policy['total_regret_ms']}`",
            ]
        )
        if policy["failure_reasons"]:
            lines.append(f"- failure reasons: `{policy['failure_reasons']}`")
        lines.extend(["", "### Steps", ""])
        for step in policy["steps"]:
            lines.append(
                f"- `{step['step_id']}` workload=`{step['workload_id']}` "
                f"pass_count=`{step['pass_count']}` / `{step['repeat_count']}` "
                f"selected=`{step['selected_manifest_ids']}` "
                f"oracle_counts=`{step['oracle_best_manifest_counts']}` "
                f"oracle_flip_rate=`{step['oracle_flip_rate']}`"
            )
        lines.append("")
    (output_dir / "holdout_report.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def run_live_scheduler_stream_holdout(
    *,
    stream_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    policies: tuple[StreamPolicy, ...] | list[StreamPolicy],
    output_dir: Path,
    repeat_count: int,
    cooldown_seconds: float = 0.0,
    scheduler: SupportAwareScheduler | None = None,
    measure_step_oracle: bool = True,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, Any]:
    if repeat_count < 2:
        raise ValueError("repeat_count must be >= 2 for a live scheduler stream holdout")

    output_dir.mkdir(parents=True, exist_ok=True)
    runs_dir = output_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    scheduler = scheduler or _build_scheduler()

    reports: list[dict[str, Any]] = []
    for run_index in range(1, repeat_count + 1):
        run_id = f"run_{run_index:03d}"
        run_dir = runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        report = evaluate_live_scheduler_stream(
            stream_requests=stream_requests,
            policies=policies,
            output_dir=run_dir,
            scheduler=scheduler,
            measure_step_oracle=measure_step_oracle,
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
        )
        reports.append({**report, "run_id": run_id})
        if cooldown_seconds > 0.0 and run_index != repeat_count:
            time.sleep(cooldown_seconds)

    aggregated = aggregate_live_scheduler_stream_reports(reports)
    _write_holdout_report(output_dir=output_dir, report=aggregated)
    return aggregated


def run_rotating_isolated_live_scheduler_stream_holdout(
    *,
    stream_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    policies: tuple[StreamPolicy, ...] | list[StreamPolicy],
    output_dir: Path,
    repeat_count: int,
    cooldown_seconds: float = 0.0,
    scheduler: SupportAwareScheduler | None = None,
    measure_step_oracle: bool = True,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, Any]:
    if repeat_count < 2:
        raise ValueError("repeat_count must be >= 2 for a live scheduler stream holdout")
    if not policies:
        raise ValueError("policies must be non-empty for rotating isolated holdout")

    output_dir.mkdir(parents=True, exist_ok=True)
    runs_dir = output_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    scheduler = scheduler or _build_scheduler()
    policies_tuple = tuple(policies)

    policy_reports_by_id: dict[str, list[dict[str, Any]]] = {
        policy.policy_id: [] for policy in policies_tuple
    }
    run_rows: list[dict[str, Any]] = []

    for run_index in range(1, repeat_count + 1):
        run_id = f"run_{run_index:03d}"
        run_dir = runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        rotation = (run_index - 1) % len(policies_tuple)
        ordered_policies = policies_tuple[rotation:] + policies_tuple[:rotation]
        run_policy_reports: list[dict[str, Any]] = []
        for policy in ordered_policies:
            policy_dir = run_dir / policy.policy_id
            policy_dir.mkdir(parents=True, exist_ok=True)
            report = evaluate_live_scheduler_stream(
                stream_requests=stream_requests,
                policies=(policy,),
                output_dir=policy_dir,
                scheduler=scheduler,
                measure_step_oracle=measure_step_oracle,
                image_host_path=image_host_path,
                app_apk_path=app_apk_path,
                test_apk_path=test_apk_path,
            )
            run_policy_reports.append(report)
            policy_reports_by_id[policy.policy_id].append({**report, "run_id": run_id})
        run_rows.append(
            {
                "run_id": run_id,
                "order": [policy.policy_id for policy in ordered_policies],
                "status": (
                    "pass"
                    if all(str(report.get("status")) == "pass" for report in run_policy_reports)
                    else "fail"
                ),
                "policy_count": len(ordered_policies),
                "failing_policy_count": sum(
                    int(report.get("failing_policy_count", 0)) for report in run_policy_reports
                ),
            }
        )
        if cooldown_seconds > 0.0 and run_index != repeat_count:
            time.sleep(cooldown_seconds)

    aggregated_policy_rows: list[dict[str, Any]] = []
    for policy in policies_tuple:
        aggregated = aggregate_live_scheduler_stream_reports(policy_reports_by_id[policy.policy_id])
        if len(aggregated["policies"]) != 1:
            raise ValueError(
                "Rotating isolated holdout expected exactly one aggregated policy row per policy. "
                f"policy_id={policy.policy_id!r} aggregated_policy_count={len(aggregated['policies'])}"
            )
        aggregated_policy_rows.append(aggregated["policies"][0])

    final_report = {
        "status": "pass" if all(run["status"] == "pass" for run in run_rows) else "fail",
        "repeat_count": len(run_rows),
        "pass_count": sum(run["status"] == "pass" for run in run_rows),
        "fail_count": sum(run["status"] != "pass" for run in run_rows),
        "policy_count": len(aggregated_policy_rows),
        "runs": run_rows,
        "policies": aggregated_policy_rows,
    }
    _write_holdout_report(output_dir=output_dir, report=final_report)
    return final_report


def run_interleaved_live_scheduler_stream_comparison(
    *,
    stream_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    arms: tuple[InterleavedComparisonArm, ...] | list[InterleavedComparisonArm],
    output_dir: Path,
    repeat_count: int,
    cooldown_seconds: float = 0.0,
    measure_step_oracle: bool = True,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, Any]:
    if repeat_count < 1:
        raise ValueError("repeat_count must be positive for interleaved comparison")
    if not arms:
        raise ValueError("arms must be non-empty for interleaved comparison")

    output_dir.mkdir(parents=True, exist_ok=True)
    runs_dir = output_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    arm_reports_by_id: dict[str, list[dict[str, Any]]] = {arm.arm_id: [] for arm in arms}
    run_rows: list[dict[str, Any]] = []

    arms_tuple = tuple(arms)
    for run_index in range(1, repeat_count + 1):
        run_id = f"run_{run_index:03d}"
        run_dir = runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        ordered_arms = arms_tuple if run_index % 2 == 1 else tuple(reversed(arms_tuple))
        run_rows.append(
            {
                "run_id": run_id,
                "order": [arm.arm_id for arm in ordered_arms],
            }
        )
        for arm in ordered_arms:
            arm_dir = run_dir / arm.arm_id
            arm_dir.mkdir(parents=True, exist_ok=True)
            report = evaluate_live_scheduler_stream(
                stream_requests=stream_requests,
                policies=arm.policies,
                output_dir=arm_dir,
                scheduler=arm.scheduler,
                measure_step_oracle=measure_step_oracle,
                image_host_path=image_host_path,
                app_apk_path=app_apk_path,
                test_apk_path=test_apk_path,
            )
            arm_reports_by_id[arm.arm_id].append({**report, "run_id": run_id})
        if cooldown_seconds > 0.0 and run_index != repeat_count:
            time.sleep(cooldown_seconds)

    aggregated_arm_rows: list[dict[str, Any]] = []
    for arm in arms_tuple:
        aggregated = aggregate_live_scheduler_stream_reports(arm_reports_by_id[arm.arm_id])
        if len(aggregated["policies"]) != 1:
            raise ValueError(
                "Interleaved comparison expected exactly one aggregated policy row per arm. "
                f"arm_id={arm.arm_id!r} aggregated_policy_count={len(aggregated['policies'])}"
            )
        arm_report = {
            **aggregated,
            "arm_id": arm.arm_id,
        }
        arm_dir = output_dir / arm.arm_id
        arm_dir.mkdir(parents=True, exist_ok=True)
        _write_holdout_report(output_dir=arm_dir, report=arm_report)
        aggregated_arm_rows.append(arm_report)

    final_report = {
        "status": "pass",
        "repeat_count": len(run_rows),
        "arms": [{"arm_id": arm.arm_id} for arm in arms_tuple],
        "runs": run_rows,
    }
    (output_dir / "comparison_summary.json").write_text(
        json.dumps(final_report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return final_report


def evaluate_live_scheduler_stream(
    *,
    stream_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    policies: tuple[StreamPolicy, ...] | list[StreamPolicy],
    output_dir: Path,
    scheduler: SupportAwareScheduler | None = None,
    measure_step_oracle: bool = True,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    logs_root = output_dir / "logs"
    logs_root.mkdir(parents=True, exist_ok=True)
    scheduler = scheduler or _build_scheduler()

    policy_rows: list[dict[str, Any]] = []
    failing_policy_count = 0

    for policy in policies:
        tracked_hot_stage_ids: tuple[str, ...] = ()
        tracked_warm_stage_states: tuple[WarmStageState, ...] = ()
        steps: list[dict[str, Any]] = []
        total_latency_ms = 0.0
        total_regret_ms = 0.0
        status = "pass"
        failure_reason: str | None = None
        failed_step_id: str | None = None
        stream_step_index = 0
        elapsed_since_previous_step_ms = 0.0

        stream_requests_tuple = tuple(stream_requests)
        for stream_step_index, stream_request in enumerate(stream_requests_tuple):
            if policy.cache_aware and elapsed_since_previous_step_ms > 0.0 and tracked_warm_stage_states:
                tracked_warm_stage_states = _merge_warm_stage_states(
                    tracked_warm_stage_states,
                    (),
                    elapsed_ms=elapsed_since_previous_step_ms,
                )
            elapsed_since_previous_step_ms = 0.0
            is_stream_reset = stream_request.reset_hot_stage_ids and stream_step_index > 0
            if stream_request.reset_hot_stage_ids:
                tracked_hot_stage_ids = ()
                tracked_warm_stage_states = ()
            manifests = policy.candidate_manifests.get(stream_request.workload_id)
            if not manifests:
                raise ValueError(
                    f"Policy {policy.policy_id!r} is missing candidate manifests for workload "
                    f"{stream_request.workload_id!r}"
                )
            effective_hot_stage_ids = tracked_hot_stage_ids if policy.cache_aware else ()
            effective_warm_stage_states = tracked_warm_stage_states if policy.cache_aware else ()
            predicted_future_manifests = (
                _predict_future_selected_manifests(
                    policy=policy,
                    pending_requests=stream_requests_tuple[stream_step_index + 1 :],
                    scheduler=scheduler,
                    tracked_hot_stage_ids=tracked_hot_stage_ids,
                    tracked_warm_stage_states=tracked_warm_stage_states,
                )
                if policy.cache_aware
                else ()
            )
            upcoming_stage_ids = (
                tuple(
                    dict.fromkeys(
                        stage.stage_id
                        for manifest in predicted_future_manifests
                        for stage in manifest.stages
                    )
                )
                if policy.cache_aware
                else ()
            )
            runtime_state = RuntimeStateSnapshot(
                queue_depth=stream_request.queue_depth,
                thermal_headroom=stream_request.thermal_headroom,
                hot_stage_ids=effective_hot_stage_ids,
                warm_stage_states=effective_warm_stage_states,
                upcoming_stage_ids=upcoming_stage_ids,
                queue_workload_ids=tuple(
                    request.workload_id for request in stream_requests_tuple[stream_step_index + 1 :]
                ),
                bounded_slack_ms=50.0 if policy.cache_aware else 0.0,
                is_stream_reset=is_stream_reset,
            )
            selected_manifest, decision, estimate = _select_manifest(
                policy=policy,
                manifests=manifests,
                runtime_state=runtime_state,
                scheduler=scheduler,
            )
            runtime_reset_stage_ids = tuple(
                str(stage_id)
                for stage_id in stream_request.metadata.get("runtime_reset_stage_ids", [])
            ) or None

            step_logs_root = logs_root / policy.policy_id / stream_request.step_id
            measured_results = (
                _measure_oracle(
                    manifests=manifests,
                    logs_root=step_logs_root / "oracle",
                    image_host_path=image_host_path,
                    app_apk_path=app_apk_path,
                    test_apk_path=test_apk_path,
                    runtime_reset_stage_ids=runtime_reset_stage_ids,
                )
                if measure_step_oracle
                else {}
            )
            selected_result = measured_results.get(selected_manifest.manifest_id)
            if selected_result is None:
                selected_result = _run_manifest_pipeline_safe(
                    manifest=selected_manifest,
                    logs_dir=step_logs_root / selected_manifest.manifest_id,
                    image_host_path=image_host_path,
                    app_apk_path=app_apk_path,
                    test_apk_path=test_apk_path,
                    runtime_reset_stage_ids=runtime_reset_stage_ids,
                )

            if measure_step_oracle:
                passing_results = [
                    result for result in measured_results.values() if result.status == "pass"
                ]
                oracle_best = (
                    min(passing_results, key=lambda result: result.total_latency_ms)
                    if passing_results
                    else None
                )
            else:
                oracle_best = None

            predicted_latency_ms = estimate["total_latency_ms"] if estimate is not None else None
            prediction_error_ms = (
                abs(predicted_latency_ms - selected_result.total_latency_ms)
                if predicted_latency_ms is not None
                else None
            )
            regret_ms = (
                selected_result.total_latency_ms - oracle_best.total_latency_ms
                if oracle_best is not None and selected_result.status == "pass"
                else None
            )
            if regret_ms is not None:
                total_regret_ms += float(regret_ms)

            step_row = {
                "step_id": stream_request.step_id,
                "workload_id": stream_request.workload_id,
                "queue_depth": stream_request.queue_depth,
                "thermal_headroom": stream_request.thermal_headroom,
                "selected_manifest_id": selected_manifest.manifest_id,
                "selected_policy_mode": policy.selection_mode,
                "effective_hot_stage_ids_before": list(effective_hot_stage_ids),
                "effective_warm_stage_states_before": _serialize_warm_stage_states(
                    effective_warm_stage_states
                ),
                "tracked_hot_stage_ids_before": list(tracked_hot_stage_ids),
                "upcoming_stage_ids": list(upcoming_stage_ids),
                "predicted_latency_ms": predicted_latency_ms,
                "measured_latency_ms": selected_result.total_latency_ms,
                "prediction_error_ms": prediction_error_ms,
                "status": selected_result.status,
                "error": selected_result.metadata.get("error"),
                "energy_mj": selected_result.metadata.get("energy_mj"),
                "mean_power_mw": selected_result.metadata.get("mean_power_mw"),
                "energy_available": selected_result.metadata.get("energy_available", False),
                "oracle_best_manifest_id": oracle_best.manifest_id if oracle_best is not None else None,
                "oracle_best_latency_ms": oracle_best.total_latency_ms if oracle_best is not None else None,
                "regret_ms": regret_ms,
                "fallback_reason": decision.fallback_reason if decision is not None else None,
                "selected_estimate": estimate,
                "planned_preloads": list(decision.planned_preloads) if decision is not None else [],
                "planned_evictions": list(decision.planned_evictions) if decision is not None else [],
                "predicted_warm_stage_ids_after": (
                    list(decision.predicted_warm_stage_ids_after) if decision is not None else []
                ),
                "selected_bundle_kind": (
                    decision.selected_bundle_kind if decision is not None else "serial"
                ),
                "selected_manifest_metadata": selected_manifest.metadata,
                "selected_resident_decisions": selected_manifest.metadata.get("resident_decisions", {}),
                "preload_results": [],
                "executed_preloads": [],
                "skipped_preloads": [],
                "preload_skip_reason": None,
                "preload_total_latency_ms": 0.0,
            }

            if selected_result.status == "pass":
                try:
                    executed_preload_manifests: list[BenchmarkRunManifest] = []
                    if (
                        decision is not None
                        and policy.metadata.get("execute_preloads", False)
                        and decision.planned_preloads
                    ):
                        preload_manifests_to_run = _select_preload_manifests(
                            planned_stage_ids=decision.planned_preloads,
                            predicted_future_manifests=predicted_future_manifests,
                            pending_requests=stream_requests_tuple[stream_step_index + 1 :],
                            candidate_manifests=policy.candidate_manifests,
                        )
                        executed_preload_manifests, skipped_preloads, preload_skip_reason = (
                            _evaluate_preload_execution_plan(
                                decision=decision,
                                preload_manifests_to_run=preload_manifests_to_run,
                                scheduler=scheduler,
                                policy=policy,
                                runtime_state=runtime_state,
                            )
                        )
                        step_row["executed_preloads"] = [
                            manifest.manifest_id for manifest in executed_preload_manifests
                        ]
                        step_row["skipped_preloads"] = skipped_preloads
                        step_row["preload_skip_reason"] = preload_skip_reason
                        if executed_preload_manifests:
                            preload_results = preload_manifests(
                                manifests=executed_preload_manifests,
                                output_dir=step_logs_root / "preload",
                                image_host_path=image_host_path,
                                app_apk_path=app_apk_path,
                                test_apk_path=test_apk_path,
                            )
                            step_row["preload_results"] = preload_results
                            step_row["preload_total_latency_ms"] = sum(
                                float(row.get("total_latency_ms", 0.0)) for row in preload_results
                            )
                except RuntimeError as exc:
                    status = "fail"
                    failed_step_id = stream_request.step_id
                    failure_reason = (
                        f"Policy {policy.policy_id} could not execute planned preloads for step "
                        f"{stream_request.step_id}: {exc}"
                    )
                    step_row["status"] = "error"
                    step_row["error"] = str(exc)
                    step_row["hot_stage_ids_after"] = list(tracked_hot_stage_ids)
                    step_row["warm_stage_states_after"] = _serialize_warm_stage_states(
                        tracked_warm_stage_states
                    )
                    steps.append(step_row)
                    break
                warm_preserved_stage_ids = tuple(
                    selected_result.metadata.get("warm_preserved_stage_ids")
                    or selected_result.metadata.get("primary_stage_ids")
                    or [stage.stage_id for stage in selected_manifest.stages]
                )
                if executed_preload_manifests:
                    warm_preserved_stage_ids = _ordered_union(
                        warm_preserved_stage_ids,
                        tuple(
                            stage.stage_id
                            for manifest in executed_preload_manifests
                            for stage in manifest.stages
                        ),
                    )
                tracked_hot_stage_ids = _ordered_union(
                    tracked_hot_stage_ids, warm_preserved_stage_ids
                )
                tracked_warm_stage_states = _merge_warm_stage_states(
                    tracked_warm_stage_states,
                    warm_preserved_stage_ids,
                    elapsed_ms=float(
                        selected_result.total_latency_ms + float(step_row["preload_total_latency_ms"])
                    ),
                )
                total_latency_ms += selected_result.total_latency_ms + float(
                    step_row["preload_total_latency_ms"]
                )
                elapsed_since_previous_step_ms = float(
                    selected_result.total_latency_ms + float(step_row["preload_total_latency_ms"])
                )
                step_row["hot_stage_ids_after"] = list(tracked_hot_stage_ids)
                step_row["warm_stage_states_after"] = _serialize_warm_stage_states(
                    tracked_warm_stage_states
                )
            else:
                status = "fail"
                failed_step_id = stream_request.step_id
                failure_reason = (
                    f"Policy {policy.policy_id} selected manifest {selected_manifest.manifest_id} "
                    f"for step {stream_request.step_id}, and the device run failed with status "
                    f"{selected_result.status}: {selected_result.metadata.get('error', '')}".rstrip()
                )
                step_row["hot_stage_ids_after"] = list(tracked_hot_stage_ids)
                step_row["warm_stage_states_after"] = _serialize_warm_stage_states(
                    tracked_warm_stage_states
                )
                steps.append(step_row)
                break

            steps.append(step_row)

        if status == "fail":
            failing_policy_count += 1

        policy_rows.append(
            {
                "policy_id": policy.policy_id,
                "selection_mode": policy.selection_mode,
                "cache_aware": policy.cache_aware,
                "description": policy.description,
                "status": status,
                "failed_step_id": failed_step_id,
                "failure_reason": failure_reason,
                "step_count": len(steps),
                "total_latency_ms": round(total_latency_ms, 4),
                "total_regret_ms": round(total_regret_ms, 4),
                "steps": steps,
            }
        )

    report = {
        "status": "pass",
        "policy_count": len(policy_rows),
        "failing_policy_count": failing_policy_count,
        "stream_length": len(tuple(stream_requests)),
        "policies": policy_rows,
    }
    _write_report(output_dir=output_dir, report=report)
    return report
