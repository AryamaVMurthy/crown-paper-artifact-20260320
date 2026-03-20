"""Verification and robustness reporting for the KnobPilot simulator."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from statistics import mean
from typing import Any

from executor.manifests import RuntimeStateSnapshot
from executor.workloads import build_quality_bounded_candidate_manifests
from scheduler.planner import SupportAwareScheduler
from simulator.model import (
    CalibrationSample,
    DEFAULT_CALIBRATION_VARIANT_ID,
    DEFAULT_STAGE_VARIANTS,
    HybridSimulator,
)


@dataclass(frozen=True)
class StageVerificationResult:
    stage_id: str
    backend: str
    variant_id: str
    measured_latency_ms: float | None
    predicted_latency_ms: float | None
    latency_ape: float | None
    measured_peak_memory_mb: float | None
    predicted_peak_memory_mb: float | None
    memory_ape: float | None
    source: str


@dataclass(frozen=True)
class SimulatorVerificationReport:
    status: str
    sample_count: int
    latency_mape: float | None
    memory_mape: float | None
    variant_best_match_rate: float | None
    variant_latency_mape: float | None
    variant_top3_recall: float | None
    blocking_reason: str
    stage_results: tuple[StageVerificationResult, ...]
    variant_holdout_results: tuple[dict[str, object], ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "sample_count": self.sample_count,
            "latency_mape": self.latency_mape,
            "memory_mape": self.memory_mape,
            "variant_best_match_rate": self.variant_best_match_rate,
            "variant_latency_mape": self.variant_latency_mape,
            "variant_top3_recall": self.variant_top3_recall,
            "blocking_reason": self.blocking_reason,
            "stage_results": [asdict(result) for result in self.stage_results],
            "variant_holdout_results": list(self.variant_holdout_results),
        }


@dataclass(frozen=True)
class RobustnessScenario:
    scenario_id: str
    runtime_state: dict[str, object]
    decisions: tuple[dict[str, object], ...]


@dataclass(frozen=True)
class SchedulerRobustnessReport:
    scenarios: tuple[RobustnessScenario, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "scenarios": [
                {
                    "scenario_id": scenario.scenario_id,
                    "runtime_state": scenario.runtime_state,
                    "decisions": list(scenario.decisions),
                }
                for scenario in self.scenarios
            ]
        }


def _safe_ape(predicted: float | None, measured: float | None) -> float | None:
    if predicted is None or measured is None or measured <= 0.0:
        return None
    return abs(predicted - measured) / measured


def build_simulator_verification_report(
    *,
    registry: dict[str, object],
    catalog: object,
    calibration_samples: tuple[CalibrationSample, ...],
    experiment_results: dict[str, object] | None = None,
) -> SimulatorVerificationReport:
    stage_results: list[StageVerificationResult] = []
    latency_errors: list[float] = []
    memory_errors: list[float] = []

    for index, sample in enumerate(calibration_samples):
        if sample.measurement_kind != "stage_total_latency_ms":
            continue
        canonical_variant_id = (
            sample.variant_id
            if sample.variant_id != DEFAULT_CALIBRATION_VARIANT_ID
            else DEFAULT_STAGE_VARIANTS[sample.stage_id]
        )
        remaining = [item for item_index, item in enumerate(calibration_samples) if item_index != index]
        simulator = HybridSimulator()
        simulator.fit(remaining)
        estimate = simulator.estimate_stage(
            stage=registry[sample.stage_id],
            variant=catalog.get(canonical_variant_id),
            runtime_state=RuntimeStateSnapshot(
                queue_depth=0,
                thermal_headroom=1.0,
                hot_stage_ids=(sample.stage_id,),
            ),
        )
        latency_error = _safe_ape(estimate.latency_ms, sample.latency_ms)
        memory_error = _safe_ape(estimate.peak_memory_mb, sample.peak_memory_mb)
        if latency_error is not None:
            latency_errors.append(latency_error)
        if memory_error is not None:
            memory_errors.append(memory_error)
        stage_results.append(
            StageVerificationResult(
                stage_id=sample.stage_id,
                backend=sample.backend,
                variant_id=canonical_variant_id,
                measured_latency_ms=sample.latency_ms,
                predicted_latency_ms=estimate.latency_ms,
                latency_ape=latency_error,
                measured_peak_memory_mb=sample.peak_memory_mb,
                predicted_peak_memory_mb=estimate.peak_memory_mb,
                memory_ape=memory_error,
                source=sample.source,
            )
        )

    variant_holdout_results = _build_variant_holdout_results(
        registry=registry,
        catalog=catalog,
        calibration_samples=calibration_samples,
        experiment_results=experiment_results or {},
    )
    best_match_values = [
        float(result["best_variant_match"])
        for result in variant_holdout_results
        if "best_variant_match" in result
    ]
    variant_latency_errors = [
        float(row["latency_ape"])
        for result in variant_holdout_results
        for row in result.get("rows", [])
        if row.get("latency_ape") is not None
    ]
    top3_recall_values = [
        float(result["top3_recall"])
        for result in variant_holdout_results
        if "top3_recall" in result
    ]
    has_variant_holdout = bool(variant_holdout_results)
    return SimulatorVerificationReport(
        status="calibrated_variant_holdout" if has_variant_holdout else "analytic_stage_backtest_only",
        sample_count=len(calibration_samples),
        latency_mape=mean(latency_errors) if latency_errors else None,
        memory_mape=mean(memory_errors) if memory_errors else None,
        variant_best_match_rate=mean(best_match_values) if best_match_values else None,
        variant_latency_mape=mean(variant_latency_errors) if variant_latency_errors else None,
        variant_top3_recall=mean(top3_recall_values) if top3_recall_values else None,
        blocking_reason=(
            "The repo now has calibrated leave-one-out FastVLM variant holdout checks plus stage backtesting, "
            "but it still lacks repeated measured end-to-end workload sweeps for full simulator closure."
        ),
        stage_results=tuple(stage_results),
        variant_holdout_results=tuple(variant_holdout_results),
    )


def build_scheduler_robustness_report(
    *,
    registry: dict[str, object],
    catalog: object,
    calibration_samples: tuple[CalibrationSample, ...],
) -> SchedulerRobustnessReport:
    simulator = HybridSimulator()
    simulator.fit(calibration_samples)
    scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)
    candidate_workloads = build_quality_bounded_candidate_manifests()
    scenarios = (
        (
            "nominal",
            RuntimeStateSnapshot(queue_depth=0, thermal_headroom=1.0, hot_stage_ids=()),
        ),
        (
            "warm_cache",
            RuntimeStateSnapshot(
                queue_depth=0,
                thermal_headroom=1.0,
                hot_stage_ids=("fastvlm.npu", "gemma270.npu", "embeddinggemma.gpu"),
            ),
        ),
        (
            "thermal_pressure",
            RuntimeStateSnapshot(queue_depth=1, thermal_headroom=0.45, hot_stage_ids=()),
        ),
        (
            "queue_backlog",
            RuntimeStateSnapshot(queue_depth=3, thermal_headroom=0.75, hot_stage_ids=()),
        ),
    )
    scenario_results: list[RobustnessScenario] = []
    for scenario_id, runtime_state in scenarios:
        decisions: list[dict[str, object]] = []
        for workload_id, manifests in candidate_workloads.items():
            decision = scheduler.choose(manifests=manifests, runtime_state=runtime_state)
            decisions.append(
                {
                    "workload_id": workload_id,
                    "selected_manifest_id": decision.selected_manifest_id,
                    "score": decision.score,
                    "latency_ms": decision.estimate.total_latency_ms,
                    "peak_memory_mb": decision.estimate.peak_memory_mb,
                    "quality_score": decision.estimate.quality_score,
                }
            )
        scenario_results.append(
            RobustnessScenario(
                scenario_id=scenario_id,
                runtime_state={
                    "queue_depth": runtime_state.queue_depth,
                    "thermal_headroom": runtime_state.thermal_headroom,
                    "hot_stage_ids": list(runtime_state.hot_stage_ids),
                },
                decisions=tuple(decisions),
            )
        )
    return SchedulerRobustnessReport(scenarios=tuple(scenario_results))


def _build_variant_holdout_results(
    *,
    registry: dict[str, object],
    catalog: object,
    calibration_samples: tuple[CalibrationSample, ...],
    experiment_results: dict[str, object],
) -> list[dict[str, object]]:
    observations = experiment_results.get("fastvlm_variant_observations", [])
    if not isinstance(observations, list) or not observations:
        return []

    stage = registry["fastvlm.npu"]
    rows: list[dict[str, Any]] = []
    observed_order: list[str] = []
    predicted_order: list[str] = []
    for observation in observations:
        if not isinstance(observation, dict):
            continue
        variant_id = str(observation["variant_id"])
        variant = catalog.get(variant_id)
        holdout_samples = [
            sample
            for sample in calibration_samples
            if not (
                sample.stage_id == "fastvlm.npu"
                and sample.measurement_kind == "ttft_ms"
                and sample.variant_id == variant_id
            )
        ]
        simulator = HybridSimulator()
        simulator.fit(holdout_samples)
        predicted_latency, prediction_source = simulator.estimate_latency_proxy(
            stage=stage,
            variant=variant,
            measurement_kind="ttft_ms",
        )
        observed_ttft = float(observation["ttft_ms"])
        rows.append(
            {
                "variant_id": variant_id,
                "observed_ttft_ms": observed_ttft,
                "predicted_latency_proxy_ms": predicted_latency,
                "latency_ape": _safe_ape(predicted_latency, observed_ttft),
                "accuracy": observation.get("accuracy"),
                "sample_count": observation.get("sample_count"),
                "prediction_source": prediction_source,
            }
        )
    if not rows:
        return []

    observed_order = [
        row["variant_id"] for row in sorted(rows, key=lambda row: float(row["observed_ttft_ms"]))
    ]
    predicted_order = [
        row["variant_id"] for row in sorted(rows, key=lambda row: float(row["predicted_latency_proxy_ms"]))
    ]
    return [
        {
            "stage_id": "fastvlm.npu",
            "metric_name": "ttft_ms",
            "holdout_kind": "leave_one_out_proxy_prediction",
            "observed_order": observed_order,
            "predicted_order": predicted_order,
            "best_observed_variant_id": observed_order[0],
            "best_predicted_variant_id": predicted_order[0],
            "best_variant_match": observed_order[0] == predicted_order[0],
            "top3_recall": _topk_recall(observed_order, predicted_order, 3),
            "rows": rows,
        }
    ]


def _topk_recall(observed_order: list[str], predicted_order: list[str], k: int) -> float:
    if not observed_order or not predicted_order or k <= 0:
        return 0.0
    observed_topk = set(observed_order[:k])
    predicted_topk = set(predicted_order[:k])
    return len(observed_topk & predicted_topk) / min(k, len(observed_topk))
