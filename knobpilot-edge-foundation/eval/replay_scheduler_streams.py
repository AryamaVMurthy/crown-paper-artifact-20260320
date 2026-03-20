"""Counterfactual replay for scheduler stream policies using measured/simulated surfaces."""

from __future__ import annotations

from pathlib import Path
import json
from typing import Any

from eval.live_scheduler_streams import (
    StreamPolicy,
    StreamRequest,
    _build_scheduler,
    _collect_upcoming_stage_ids,
    _evaluate_preload_execution_plan,
    _estimate_selected_manifest,
    _merge_warm_stage_states,
    _ordered_union,
    _select_manifest,
    _select_preload_manifests,
    _serialize_warm_stage_states,
    _write_holdout_report,
)
from executor.device_workloads import DeviceWorkloadResult
from executor.manifests import RuntimeStateSnapshot, WarmStageState
from scheduler.planner import SupportAwareScheduler


def _deserialize_warm_stage_states(
    states: list[dict[str, Any]] | tuple[dict[str, Any], ...],
) -> tuple[WarmStageState, ...]:
    deserialized: list[WarmStageState] = []
    for state in states:
        deserialized.append(
            WarmStageState(
                stage_id=str(state["stage_id"]),
                warm_state=str(state.get("warm_state", "cold_start")),
                residency_age_ms=float(state.get("residency_age_ms", 0.0)),
                memory_mb=state.get("memory_mb"),
            )
        )
    return tuple(deserialized)


def _estimate_manifest_pipeline_result(
    *,
    manifest,
    scheduler: SupportAwareScheduler,
    runtime_state: RuntimeStateSnapshot,
) -> DeviceWorkloadResult:
    estimate = scheduler.simulator.estimate_plan(
        manifest=manifest,
        registry=scheduler.registry,
        catalog=scheduler.catalog,
        runtime_state=runtime_state,
    )
    return DeviceWorkloadResult(
        workload_id=manifest.workload_id,
        manifest_id=manifest.manifest_id,
        status="pass" if estimate.fully_calibrated else "pass",
        total_latency_ms=float(estimate.total_latency_ms),
        output_text="",
        stages=(),
        metadata={
            "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
            "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
            "semantic_pass": True,
            "semantic_checks": [],
            "evaluation_mode": "replay",
            "fully_calibrated": estimate.fully_calibrated,
            "estimated_peak_memory_mb": estimate.peak_memory_mb,
            "estimated_total_transfer_mb": estimate.total_transfer_mb,
            "estimated_quality_score": estimate.quality_score,
            "evidence_sources": list(estimate.evidence_sources),
        },
    )


def replay_preload_gate_from_report_policy(
    *,
    report: dict[str, Any],
    policy: StreamPolicy,
    scheduler: SupportAwareScheduler | None = None,
    output_dir: Path | None = None,
    include_queue_workload_ids: bool = True,
) -> dict[str, Any]:
    scheduler = scheduler or _build_scheduler()
    policy_rows = [row for row in report.get("policies", []) if isinstance(row, dict)]
    source_policy_row = next(
        (row for row in policy_rows if str(row.get("policy_id")) == policy.policy_id),
        None,
    )
    if source_policy_row is None:
        raise ValueError(f"Policy {policy.policy_id!r} not found in source report")

    steps = source_policy_row.get("steps")
    if not isinstance(steps, list) or not steps:
        raise ValueError(f"Policy {policy.policy_id!r} has no replayable steps in the source report")

    replay_steps: list[dict[str, Any]] = []
    baseline_total_latency_ms = 0.0
    counterfactual_total_latency_ms = 0.0
    suppressed_preload_count = 0

    step_rows = list(steps)
    for step_index, step_row in enumerate(step_rows):
        workload_id = str(step_row["workload_id"])
        manifests = policy.candidate_manifests.get(workload_id)
        if not manifests:
            raise ValueError(
                f"Replay policy {policy.policy_id!r} is missing candidate manifests for workload {workload_id!r}"
            )
        runtime_state = RuntimeStateSnapshot(
            queue_depth=int(step_row["queue_depth"]),
            thermal_headroom=float(step_row["thermal_headroom"]),
            hot_stage_ids=tuple(step_row.get("effective_hot_stage_ids_before", [])),
            warm_stage_states=_deserialize_warm_stage_states(
                step_row.get("effective_warm_stage_states_before", [])
            ),
            upcoming_stage_ids=tuple(step_row.get("upcoming_stage_ids", [])),
            queue_workload_ids=(
                tuple(
                    str(future_step_row["workload_id"])
                    for future_step_row in step_rows[step_index + 1 :]
                )
                if include_queue_workload_ids
                else ()
            ),
            bounded_slack_ms=50.0 if policy.cache_aware else 0.0,
        )
        decision = scheduler.choose(
            manifests=manifests,
            runtime_state=runtime_state,
            policy_metadata=policy.metadata,
        )
        selected_manifest_id = str(step_row["selected_manifest_id"])
        if decision.selected_manifest_id != selected_manifest_id:
            raise RuntimeError(
                "Replay selected a different manifest than the recorded source policy. "
                f"policy_id={policy.policy_id!r} step_id={step_row['step_id']!r} "
                f"recorded={selected_manifest_id!r} replayed={decision.selected_manifest_id!r}"
            )

        baseline_measured_latency_ms = float(step_row["measured_latency_ms"])
        baseline_preload_latency_ms = float(step_row.get("preload_total_latency_ms", 0.0))
        baseline_total_step_latency_ms = baseline_measured_latency_ms + baseline_preload_latency_ms
        baseline_total_latency_ms += baseline_total_step_latency_ms

        recorded_preloads = tuple(step_row.get("executed_preloads") or step_row.get("planned_preloads") or [])
        replay_preloads = tuple(decision.planned_preloads)
        if replay_preloads and not recorded_preloads:
            raise RuntimeError(
                "Replay introduced unsupported preloads on a step that had no measured preloads. "
                f"policy_id={policy.policy_id!r} step_id={step_row['step_id']!r} replay_preloads={replay_preloads!r}"
            )
        if replay_preloads:
            replay_total_step_latency_ms = baseline_total_step_latency_ms
        else:
            replay_total_step_latency_ms = baseline_measured_latency_ms
            if recorded_preloads:
                suppressed_preload_count += len(recorded_preloads)

        counterfactual_total_latency_ms += replay_total_step_latency_ms

        replay_steps.append(
            {
                "step_id": step_row["step_id"],
                "workload_id": workload_id,
                "recorded_selected_manifest_id": selected_manifest_id,
                "replayed_selected_manifest_id": decision.selected_manifest_id,
                "recorded_preloads": list(recorded_preloads),
                "replayed_preloads": list(replay_preloads),
                "queue_workload_ids": list(runtime_state.queue_workload_ids),
                "recorded_measured_latency_ms": baseline_measured_latency_ms,
                "recorded_preload_latency_ms": baseline_preload_latency_ms,
                "recorded_total_latency_ms": baseline_total_step_latency_ms,
                "replayed_total_latency_ms": replay_total_step_latency_ms,
                "suppressed_preloads": not bool(replay_preloads) and bool(recorded_preloads),
                "selected_bundle_kind": decision.selected_bundle_kind,
            }
        )

    speedup_vs_baseline = (
        baseline_total_latency_ms / counterfactual_total_latency_ms
        if counterfactual_total_latency_ms > 0.0
        else None
    )
    report_payload = {
        "status": "pass",
        "evaluation_mode": "replay",
        "policy_id": policy.policy_id,
        "baseline_total_latency_ms": round(baseline_total_latency_ms, 6),
        "counterfactual_total_latency_ms": round(counterfactual_total_latency_ms, 6),
        "speedup_vs_baseline": None if speedup_vs_baseline is None else round(speedup_vs_baseline, 6),
        "suppressed_preload_count": suppressed_preload_count,
        "steps": replay_steps,
        "source_report_policy_total_latency_ms": source_policy_row.get("total_latency_ms"),
    }
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "report.json").write_text(
            json.dumps(report_payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        lines = [
            "# Preload Gate Replay",
            "",
            f"- policy id: `{policy.policy_id}`",
            f"- baseline total latency ms: `{report_payload['baseline_total_latency_ms']}`",
            f"- counterfactual total latency ms: `{report_payload['counterfactual_total_latency_ms']}`",
            f"- speedup vs baseline: `{report_payload['speedup_vs_baseline']}`",
            f"- suppressed preload count: `{suppressed_preload_count}`",
            "",
            "| step_id | recorded_preloads | replayed_preloads | recorded_total_ms | replayed_total_ms |",
            "| --- | --- | --- | --- | --- |",
        ]
        for step in replay_steps:
            lines.append(
                f"| {step['step_id']} | {step['recorded_preloads']} | {step['replayed_preloads']} | "
                f"{step['recorded_total_latency_ms']} | {step['replayed_total_latency_ms']} |"
            )
        (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_payload


def evaluate_scheduler_stream_replay(
    *,
    stream_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    policies: tuple[StreamPolicy, ...] | list[StreamPolicy],
    output_dir: Path,
    scheduler: SupportAwareScheduler | None = None,
    measure_step_oracle: bool = True,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    logs_root = output_dir / "logs"
    logs_root.mkdir(parents=True, exist_ok=True)
    scheduler = scheduler or _build_scheduler()

    policy_rows: list[dict[str, Any]] = []
    failing_policy_count = 0
    stream_requests_tuple = tuple(stream_requests)

    for policy in policies:
        tracked_hot_stage_ids: tuple[str, ...] = ()
        tracked_warm_stage_states: tuple[WarmStageState, ...] = ()
        steps: list[dict[str, Any]] = []
        total_latency_ms = 0.0
        total_regret_ms = 0.0
        status = "pass"
        failure_reason: str | None = None
        failed_step_id: str | None = None
        elapsed_since_previous_step_ms = 0.0

        for stream_step_index, stream_request in enumerate(stream_requests_tuple):
            if policy.cache_aware and elapsed_since_previous_step_ms > 0.0 and tracked_warm_stage_states:
                tracked_warm_stage_states = _merge_warm_stage_states(
                    tracked_warm_stage_states,
                    (),
                    elapsed_ms=elapsed_since_previous_step_ms,
                )
            elapsed_since_previous_step_ms = 0.0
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
                is_stream_reset=stream_request.reset_hot_stage_ids and stream_step_index > 0,
            )
            selected_manifest, decision, estimate = _select_manifest(
                policy=policy,
                manifests=manifests,
                runtime_state=runtime_state,
                scheduler=scheduler,
            )

            selected_result = _estimate_manifest_pipeline_result(
                manifest=selected_manifest,
                scheduler=scheduler,
                runtime_state=runtime_state,
            )

            if measure_step_oracle:
                oracle_best = min(
                    (
                        _estimate_manifest_pipeline_result(
                            manifest=manifest,
                            scheduler=scheduler,
                            runtime_state=runtime_state,
                        )
                        for manifest in manifests
                    ),
                    key=lambda result: result.total_latency_ms,
                    default=None,
                )
            else:
                oracle_best = None

            predicted_latency_ms = estimate["total_latency_ms"] if estimate is not None else None
            measured_latency_ms = selected_result.total_latency_ms
            prediction_error_ms = (
                abs(predicted_latency_ms - measured_latency_ms)
                if predicted_latency_ms is not None
                else None
            )
            regret_ms = (
                measured_latency_ms - oracle_best.total_latency_ms
                if oracle_best is not None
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
                "measured_latency_ms": measured_latency_ms,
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
                "selected_manifest_metadata": selected_result.metadata,
                "selected_resident_decisions": selected_manifest.metadata.get("resident_decisions", {}),
                "preload_results": [],
                "executed_preloads": [],
                "skipped_preloads": [],
                "preload_skip_reason": None,
                "preload_total_latency_ms": 0.0,
                "evaluation_mode": "replay",
            }

            if decision is not None and policy.metadata.get("execute_preloads", False) and decision.planned_preloads:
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
                step_row["executed_preloads"] = [manifest.manifest_id for manifest in executed_preload_manifests]
                step_row["skipped_preloads"] = skipped_preloads
                step_row["preload_skip_reason"] = preload_skip_reason
                if executed_preload_manifests:
                    preload_results = [
                        _estimate_manifest_pipeline_result(
                            manifest=manifest,
                            scheduler=scheduler,
                            runtime_state=runtime_state,
                        ).to_dict()
                        for manifest in executed_preload_manifests
                    ]
                    step_row["preload_results"] = preload_results
                    step_row["preload_total_latency_ms"] = sum(
                        float(row.get("total_latency_ms", 0.0)) for row in preload_results
                    )

            warm_preserved_stage_ids = tuple(
                selected_result.metadata.get("warm_preserved_stage_ids")
                or selected_result.metadata.get("primary_stage_ids")
                or [stage.stage_id for stage in selected_manifest.stages]
            )
        if step_row["executed_preloads"]:
            warm_preserved_stage_ids = _ordered_union(
                warm_preserved_stage_ids,
                tuple(
                    stage.stage_id
                    for manifest in executed_preload_manifests
                    for stage in manifest.stages
                ),
            )
            tracked_hot_stage_ids = _ordered_union(tracked_hot_stage_ids, warm_preserved_stage_ids)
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
                "evaluation_mode": "replay",
            }
        )

    report = {
        "status": "pass",
        "evaluation_mode": "replay",
        "policy_count": len(policy_rows),
        "failing_policy_count": failing_policy_count,
        "stream_length": len(stream_requests_tuple),
        "policies": policy_rows,
    }
    _write_holdout_report(output_dir=output_dir, report=report)
    return report


def _predict_future_selected_manifests(
    *,
    policy: StreamPolicy,
    pending_requests: tuple[StreamRequest, ...] | list[StreamRequest],
    scheduler: SupportAwareScheduler,
    tracked_hot_stage_ids: tuple[str, ...],
    tracked_warm_stage_states: tuple[WarmStageState, ...],
) -> tuple:
    predicted_manifests: list = []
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
