"""Schedulers for discrete multimodal manifests."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from statistics import median

from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot
from executor.workloads import infer_warm_preserved_stage_ids
from scheduler.profile_gate import (
    NPUComboBank,
    PhaseOwnershipBank,
    SparseControllerBank,
    load_npu_combo_bank,
    load_phase_ownership_bank,
    load_sparse_controller_bank,
)
from simulator.model import HybridSimulator, PlanEstimate, StageEstimate
from stage.models import StageDefinition


VTCM_ENV_NAME = "LITERT_LM_QNN_VTCM_SIZE_MB"
HTP_ENV_NAME = "LITERT_LM_QNN_HTP_PERFORMANCE_MODE"
DEFAULT_CACHE_ROOT = "/data/local/tmp/knobpilot_cache"


@dataclass(frozen=True)
class CurveBank:
    cpu_thread_speedups_by_stage: dict[str, dict[int, float]] = field(default_factory=dict)
    cpu_cache_speedups_by_stage: dict[str, dict[str, float]] = field(default_factory=dict)
    npu_vtcm_speedups_by_stage: dict[str, dict[int, float]] = field(default_factory=dict)
    npu_cache_speedups_by_stage: dict[str, dict[str, float]] = field(default_factory=dict)
    npu_htp_speedups_by_stage: dict[str, dict[str, float]] = field(default_factory=dict)
    npu_htp_vtcm_combo_speedups_by_stage: dict[str, dict[tuple[str, int], float]] = field(
        default_factory=dict
    )


@dataclass(frozen=True)
class StreamValidationBank:
    allowed_tuning_by_workload_stage: dict[str, dict[str, dict[str, object]]] = field(default_factory=dict)


@dataclass(frozen=True)
class SchedulerDecision:
    selected_manifest_id: str
    score: float
    estimate: PlanEstimate
    ranking: tuple[tuple[str, float], ...]
    planned_preloads: tuple[str, ...] = ()
    planned_evictions: tuple[str, ...] = ()
    predicted_warm_stage_ids_after: tuple[str, ...] = ()
    selected_bundle_kind: str = "serial"
    fallback_reason: str | None = None
    selected_manifest_metadata: dict[str, object] | None = None


def load_curve_bank(*, repo_root: Path) -> CurveBank:
    reports_root = repo_root / "docs" / "reports"
    if not reports_root.is_dir():
        raise FileNotFoundError(f"Missing reports root for curve bank loading: {reports_root}")
    return CurveBank(
        cpu_thread_speedups_by_stage=_load_sweep_speedups(
            reports_root=reports_root,
            pattern="*_cpu_thread_sweep_*/report.json",
            value_key="thread_count",
            baseline_key="baseline_thread_count",
        ),
        cpu_cache_speedups_by_stage=_load_sweep_speedups(
            reports_root=reports_root,
            pattern="*_cpu_cache_sweep_*/report.json",
            value_key="cache_state",
            baseline_key="baseline_cache_state",
        ),
        npu_vtcm_speedups_by_stage=_load_sweep_speedups(
            reports_root=reports_root,
            pattern="*_npu_vtcm_sweep_*/report.json",
            value_key="vtcm_size_mb",
            baseline_key="baseline_vtcm_size_mb",
        ),
        npu_cache_speedups_by_stage=_load_sweep_speedups(
            reports_root=reports_root,
            pattern="*_npu_cache_sweep_*/report.json",
            value_key="cache_state",
            baseline_key="baseline_cache_state",
        ),
        npu_htp_speedups_by_stage=_load_sweep_speedups(
            reports_root=reports_root,
            pattern="*_npu_htp_sweep_*/report.json",
            value_key="mode",
            baseline_key="baseline_mode",
        ),
        npu_htp_vtcm_combo_speedups_by_stage=_load_joint_sweep_speedups(
            reports_root=reports_root,
            pattern="*_npu_htp_vtcm_combo_sweep_*/report.json",
        ),
    )


def load_stream_validation_bank(*, repo_root: Path) -> StreamValidationBank:
    reports_root = repo_root / "docs" / "reports"
    if not reports_root.is_dir():
        raise FileNotFoundError(f"Missing reports root for stream validation loading: {reports_root}")
    allowed: dict[str, dict[str, dict[str, object]]] = {}
    voice_vtcm_summary = reports_root / "voice_repeat_hot_vtcm_curve_20260318" / "summary.json"
    if voice_vtcm_summary.is_file():
        payload = json.loads(voice_vtcm_summary.read_text(encoding="utf-8"))
        best = payload.get("best", {})
        if best.get("status") != "pass":
            raise ValueError(f"Voice VTCM stream validation summary is not passing: {voice_vtcm_summary}")
        best_vtcm_mb = int(best["vtcm_size_mb"])
        allowed.setdefault("voice_assistant", {})["gemma270.npu"] = {
            "selected_vtcm_size_mb": best_vtcm_mb,
        }
    return StreamValidationBank(allowed_tuning_by_workload_stage=allowed)


def _load_sweep_speedups(
    *,
    reports_root: Path,
    pattern: str,
    value_key: str,
    baseline_key: str,
) -> dict[str, dict[object, float]]:
    speedups_by_stage: dict[str, dict[object, float]] = {}
    report_paths = sorted(reports_root.glob(pattern))
    latest_by_stage: dict[str, Path] = {}
    for report_path in report_paths:
        stage_id = _stage_id_from_report_dir(report_path.parent.name)
        latest_by_stage[stage_id] = report_path
    for stage_id, report_path in latest_by_stage.items():
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        rows = payload.get("rows")
        summary = payload.get("summary", {})
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"Missing rows in measured sweep report: {report_path}")
        baseline_value = summary.get(baseline_key)
        baseline_row = next((row for row in rows if row.get(value_key) == baseline_value), None)
        if baseline_row is None:
            raise ValueError(
                f"Missing baseline row in measured sweep report {report_path} for {value_key}={baseline_value!r}"
            )
        baseline_latency_ms = float(baseline_row["latency_ms"])
        if baseline_latency_ms <= 0.0:
            raise ValueError(f"Non-positive baseline latency in measured sweep report: {report_path}")
        stage_speedups: dict[object, float] = {}
        for row in rows:
            latency_ms = float(row["latency_ms"])
            if latency_ms <= 0.0:
                raise ValueError(f"Non-positive latency in measured sweep report: {report_path}")
            stage_speedups[row[value_key]] = baseline_latency_ms / latency_ms
        speedups_by_stage[stage_id] = stage_speedups
    return speedups_by_stage


def _load_joint_sweep_speedups(
    *,
    reports_root: Path,
    pattern: str,
) -> dict[str, dict[tuple[str, int], float]]:
    speedups_by_stage: dict[str, dict[tuple[str, int], float]] = {}
    report_paths = sorted(reports_root.glob(pattern))
    latest_by_stage: dict[str, Path] = {}
    for report_path in report_paths:
        stage_id = _stage_id_from_report_dir(report_path.parent.name)
        latest_by_stage[stage_id] = report_path
    for stage_id, report_path in latest_by_stage.items():
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        rows = payload.get("rows")
        summary = payload.get("summary", {})
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"Missing rows in measured sweep report: {report_path}")
        baseline_mode = summary.get("baseline_mode")
        baseline_vtcm_size_mb = summary.get("baseline_vtcm_size_mb")
        baseline_row = next(
            (
                row
                for row in rows
                if row.get("mode") == baseline_mode
                and int(row.get("vtcm_size_mb", -1)) == int(baseline_vtcm_size_mb)
            ),
            None,
        )
        if baseline_row is None:
            raise ValueError(
                "Missing baseline row in measured joint sweep report "
                f"{report_path} for mode={baseline_mode!r}, vtcm_size_mb={baseline_vtcm_size_mb!r}"
            )
        baseline_latency_ms = float(baseline_row["latency_ms"])
        if baseline_latency_ms <= 0.0:
            raise ValueError(f"Non-positive baseline latency in measured sweep report: {report_path}")
        stage_speedups: dict[tuple[str, int], float] = {}
        for row in rows:
            latency_ms = float(row["latency_ms"])
            if latency_ms <= 0.0:
                raise ValueError(f"Non-positive latency in measured sweep report: {report_path}")
            mode = str(row["mode"])
            vtcm_size_mb = int(row["vtcm_size_mb"])
            stage_speedups[(mode, vtcm_size_mb)] = baseline_latency_ms / latency_ms
        speedups_by_stage[stage_id] = stage_speedups
    return speedups_by_stage


def _stage_id_from_report_dir(report_dir_name: str) -> str:
    parts = report_dir_name.split("_")
    if len(parts) < 4:
        raise ValueError(f"Cannot infer stage id from report dir {report_dir_name!r}")
    return f"{parts[0]}.{parts[1]}"


def _backend_pattern_for_manifest(manifest: BenchmarkRunManifest) -> str:
    backends = [stage.stage_id.rsplit(".", 1)[-1] for stage in manifest.stages]
    return "->".join(backends)


def _backend_family_for_pattern(backend_pattern: str) -> str:
    if backend_pattern == "cpu":
        return "cpu"
    if backend_pattern == "npu":
        return "npu_only"
    if backend_pattern == "cpu->npu":
        return "heterogeneous_cpu_npu"
    if backend_pattern == "npu->cpu->npu":
        return "heterogeneous_npu_cpu_npu"
    if backend_pattern == "cpu->npu->cpu":
        return "heterogeneous_cpu_npu_cpu"
    if backend_pattern == "npu->cpu":
        return "heterogeneous_npu_cpu"
    return f"heterogeneous_{backend_pattern.replace('->', '_')}"


def _runtime_state_regime(runtime_state: RuntimeStateSnapshot) -> str:
    if runtime_state.is_stream_reset:
        return "true_reset"
    warm_states = {stage_state.warm_state for stage_state in runtime_state.warm_stage_states}
    if "warm_resident" in warm_states:
        return "warm_resident"
    if "warm_cache" in warm_states:
        return "warm_cache"
    return "cold_cache"


class SupportAwareScheduler:
    """Pick the best feasible manifest using simulator predictions."""

    def __init__(self, registry: dict[str, StageDefinition], catalog: object, simulator: HybridSimulator):
        self.registry = registry
        self.catalog = catalog
        self.simulator = simulator

    def score(self, estimate: PlanEstimate, runtime_state: RuntimeStateSnapshot) -> float:
        thermal_bonus = runtime_state.thermal_headroom * 4.0
        warm_bonus = self._estimate_warm_bonus(estimate=estimate, runtime_state=runtime_state)
        base_score = round(
            (estimate.quality_score * 100.0)
            - (estimate.total_latency_ms * 0.05)
            - (estimate.peak_memory_mb * 0.01)
            - (estimate.total_transfer_mb * 0.2)
            + thermal_bonus,
            6,
        )
        return round(base_score + warm_bonus, 6)

    def _estimate_warm_bonus(self, *, estimate: PlanEstimate, runtime_state: RuntimeStateSnapshot) -> float:
        effective_hot = set(runtime_state.effective_hot_stage_ids())
        upcoming = set(runtime_state.upcoming_stage_ids)
        warm_bonus = 0.0
        for stage_estimate in estimate.stage_estimates:
            if stage_estimate.stage_id in effective_hot:
                warm_bonus += 2.0
            if stage_estimate.stage_id in upcoming:
                warm_bonus += min(12.0, stage_estimate.cold_load_penalty_ms * 0.01)
        return warm_bonus

    def _estimate_stage_warm_value(self, stage_id: str) -> float:
        samples = getattr(self.simulator, "_samples", {})
        stage_defaults = getattr(self.simulator, "_stage_default_samples", {})
        warm_samples = getattr(self.simulator, "_warm_total_samples", {})
        best_value = 0.0
        for (sample_stage_id, _, _), sample in samples.items():
            if sample_stage_id != stage_id:
                continue
            cold_penalty = sample.cold_load_penalty_ms or 0.0
            best_value = max(best_value, cold_penalty)
        for (sample_stage_id, _), sample in stage_defaults.items():
            if sample_stage_id != stage_id:
                continue
            cold_penalty = sample.cold_load_penalty_ms or 0.0
            best_value = max(best_value, cold_penalty)
        for (sample_stage_id, _, _), warm_sample in warm_samples.items():
            if sample_stage_id != stage_id or warm_sample.latency_ms is None:
                continue
            best_value = max(best_value, 100.0)
        return best_value

    def estimate_stage_warm_value_ms(self, stage_id: str) -> float:
        return self._estimate_stage_warm_value(stage_id)

    def _plan_preloads(
        self,
        *,
        selected_stage_ids: tuple[str, ...],
        runtime_state: RuntimeStateSnapshot,
        policy_metadata: dict[str, object] | None = None,
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        effective_hot = list(runtime_state.effective_hot_stage_ids())
        future_candidates = [
            stage_id
            for stage_id in runtime_state.upcoming_stage_ids
            if stage_id not in effective_hot and stage_id not in selected_stage_ids
        ]
        ranked = sorted(
            future_candidates,
            key=lambda stage_id: self._estimate_stage_warm_value(stage_id),
            reverse=True,
        )
        planned_preloads: list[str] = []
        if ranked and (runtime_state.memory_headroom_mb is None or runtime_state.memory_headroom_mb > 0.0):
            best_stage_id = ranked[0]
            if self._estimate_stage_warm_value(best_stage_id) > 0.0:
                planned_preloads.append(best_stage_id)
        predicted_warm_stage_ids_after = list(effective_hot)
        for stage_id in selected_stage_ids:
            if stage_id not in predicted_warm_stage_ids_after:
                predicted_warm_stage_ids_after.append(stage_id)
        for stage_id in planned_preloads:
            if stage_id not in predicted_warm_stage_ids_after:
                predicted_warm_stage_ids_after.append(stage_id)
        return tuple(planned_preloads), tuple(predicted_warm_stage_ids_after)

    def choose(
        self,
        manifests: list[BenchmarkRunManifest],
        runtime_state: RuntimeStateSnapshot,
        policy_metadata: dict[str, object] | None = None,
    ) -> SchedulerDecision:
        ranking: list[tuple[str, float, PlanEstimate]] = []
        for manifest in manifests:
            manifest.validate(registry=self.registry, catalog=self.catalog)
            estimate = self.simulator.estimate_plan(
                manifest=manifest,
                registry=self.registry,
                catalog=self.catalog,
                runtime_state=runtime_state,
            )
            ranking.append((manifest.manifest_id, self.score(estimate, runtime_state), estimate))
        if not ranking:
            raise ValueError("No feasible manifests provided to scheduler")
        calibrated_ranking = [item for item in ranking if item[2].fully_calibrated]
        effective_ranking = calibrated_ranking if calibrated_ranking else ranking
        effective_ranking.sort(key=lambda item: item[1], reverse=True)
        selected_manifest_id, score, estimate = effective_ranking[0]
        selected_manifest = next(manifest for manifest in manifests if manifest.manifest_id == selected_manifest_id)
        selected_stage_ids = tuple(stage.stage_id for stage in selected_manifest.stages)
        planned_preloads, predicted_warm_stage_ids_after = self._plan_preloads(
            selected_stage_ids=selected_stage_ids,
            runtime_state=runtime_state,
            policy_metadata=policy_metadata,
        )
        fallback_reason = None
        if not estimate.fully_calibrated:
            fallback_reason = (
                "No fully calibrated manifest was available; scheduler selected the best analytic-backed plan "
                f"with uncalibrated stages: {', '.join(estimate.uncalibrated_stage_ids)}"
            )
        return SchedulerDecision(
            selected_manifest_id=selected_manifest_id,
            score=score,
            estimate=estimate,
            ranking=tuple((manifest_id, item_score) for manifest_id, item_score, _ in effective_ranking),
            planned_preloads=planned_preloads,
            planned_evictions=(),
            predicted_warm_stage_ids_after=predicted_warm_stage_ids_after,
            selected_bundle_kind="serial_with_preload" if planned_preloads else "serial",
            fallback_reason=fallback_reason,
        )


class ResidentSetCacheScheduler(SupportAwareScheduler):
    """Latency-first scheduler driven by measured cache/thread/VTCM curves."""

    def __init__(
        self,
        registry: dict[str, StageDefinition],
        catalog: object,
        simulator: HybridSimulator,
        *,
        curve_bank: CurveBank | None = None,
        stream_validation_bank: StreamValidationBank | None = None,
        phase_ownership_bank: PhaseOwnershipBank | None = None,
        sparse_controller_bank: SparseControllerBank | None = None,
        npu_combo_bank: NPUComboBank | None = None,
        repo_root: Path | None = None,
    ):
        super().__init__(registry=registry, catalog=catalog, simulator=simulator)
        if curve_bank is None:
            if repo_root is None:
                raise ValueError("ResidentSetCacheScheduler requires either curve_bank or repo_root")
            curve_bank = load_curve_bank(repo_root=repo_root)
        if stream_validation_bank is None and repo_root is not None:
            stream_validation_bank = load_stream_validation_bank(repo_root=repo_root)
        if phase_ownership_bank is None and repo_root is not None:
            phase_ownership_bank = load_phase_ownership_bank(repo_root=repo_root)
        if sparse_controller_bank is None and repo_root is not None:
            sparse_controller_bank = load_sparse_controller_bank(repo_root=repo_root)
        if npu_combo_bank is None and repo_root is not None:
            npu_combo_bank = load_npu_combo_bank(repo_root=repo_root)
        self.curve_bank = curve_bank
        self.stream_validation_bank = stream_validation_bank or StreamValidationBank()
        self.phase_ownership_bank = phase_ownership_bank
        self.sparse_controller_bank = sparse_controller_bank
        self.npu_combo_bank = npu_combo_bank
        self.memory_penalty_per_mb = self._fit_memory_penalty_per_mb()

    def _validation_enabled(self) -> bool:
        return bool(self.stream_validation_bank.allowed_tuning_by_workload_stage)

    def _phase_ownership_alignment(
        self,
        *,
        manifest: BenchmarkRunManifest,
        runtime_state: RuntimeStateSnapshot,
    ) -> dict[str, object]:
        if self.phase_ownership_bank is None:
            return {
                "applied": False,
                "has_row": False,
                "match": False,
                "manifest_backend_pattern": _backend_pattern_for_manifest(manifest),
                "manifest_backend_family": _backend_family_for_pattern(_backend_pattern_for_manifest(manifest)),
                "state_regime": _runtime_state_regime(runtime_state),
            }
        state_regime = _runtime_state_regime(runtime_state)
        key = (manifest.workload_id, state_regime)
        winner_backend_family = self.phase_ownership_bank.winner_backend_family_by_workload_state.get(key)
        winner_manifest_id = self.phase_ownership_bank.winner_manifest_id_by_workload_state.get(key)
        ownership_class = self.phase_ownership_bank.ownership_class_by_workload_state.get(key)
        headline_speedup = self.phase_ownership_bank.headline_speedup_by_workload_state.get(key)
        manifest_backend_pattern = _backend_pattern_for_manifest(manifest)
        manifest_backend_family = _backend_family_for_pattern(manifest_backend_pattern)
        has_row = winner_backend_family is not None
        match = has_row and manifest_backend_family == winner_backend_family
        return {
            "applied": True,
            "has_row": has_row,
            "match": match,
            "state_regime": state_regime,
            "winner_backend_family": winner_backend_family,
            "winner_manifest_id": winner_manifest_id,
            "ownership_class": ownership_class,
            "headline_speedup": headline_speedup,
            "manifest_backend_pattern": manifest_backend_pattern,
            "manifest_backend_family": manifest_backend_family,
        }

    def choose(
        self,
        manifests: list[BenchmarkRunManifest],
        runtime_state: RuntimeStateSnapshot,
        policy_metadata: dict[str, object] | None = None,
    ) -> SchedulerDecision:
        ranking: list[tuple[BenchmarkRunManifest, PlanEstimate, float, dict[str, object], tuple[str, ...], tuple[str, ...], float]] = []
        phase_alignments = {
            manifest.manifest_id: self._phase_ownership_alignment(manifest=manifest, runtime_state=runtime_state)
            for manifest in manifests
        }
        matching_manifest_ids = [
            manifest_id
            for manifest_id, alignment in phase_alignments.items()
            if bool(alignment.get("match"))
        ]
        phase_ownership_gate: dict[str, object] | None = None
        for manifest in manifests:
            manifest.validate(registry=self.registry, catalog=self.catalog)
            estimate = self.simulator.estimate_plan(
                manifest=manifest,
                registry=self.registry,
                catalog=self.catalog,
                runtime_state=runtime_state,
            )
            objective_ms, metadata, planned_evictions, predicted_selected_hot = self._objective_for_manifest(
                manifest=manifest,
                estimate=estimate,
                runtime_state=runtime_state,
                policy_metadata=policy_metadata,
            )
            base_score = super().score(estimate, runtime_state)
            ranking.append(
                (
                    manifest,
                    estimate,
                    objective_ms,
                    metadata,
                    planned_evictions,
                    predicted_selected_hot,
                    base_score,
                )
            )
        if not ranking:
            raise ValueError("No feasible manifests provided to scheduler")
        effective_ranking_source = ranking
        gate_row = next((alignment for alignment in phase_alignments.values() if bool(alignment.get("has_row"))), None)
        if gate_row is not None:
            phase_ownership_gate = {
                "applied": True,
                "state_regime": gate_row["state_regime"],
                "winner_backend_family": gate_row["winner_backend_family"],
                "winner_manifest_id": gate_row["winner_manifest_id"],
                "ownership_class": gate_row["ownership_class"],
                "headline_speedup": gate_row["headline_speedup"],
                "matched_manifest_ids": matching_manifest_ids,
            }
            if matching_manifest_ids:
                effective_ranking_source = [
                    item for item in ranking if item[0].manifest_id in matching_manifest_ids
                ]
            else:
                phase_ownership_gate["fallback_reason"] = (
                    "Phase-ownership bank had no matching manifest family for the current workload/state regime; "
                    "scheduler retained the full feasible set."
                )
        calibrated_ranking = [item for item in effective_ranking_source if item[1].fully_calibrated]
        effective_ranking = calibrated_ranking if calibrated_ranking else effective_ranking_source
        effective_ranking.sort(key=lambda item: (item[2], -item[6]))
        selected_manifest, estimate, objective_ms, metadata, planned_evictions, predicted_selected_hot, _base_score = effective_ranking[0]
        selected_manifest_id = selected_manifest.manifest_id
        score = round(-objective_ms, 6)
        selected_stage_ids = tuple(stage.stage_id for stage in selected_manifest.stages)
        planned_preloads = self._plan_resident_preloads(
            manifest=selected_manifest,
            selected_stage_ids=selected_stage_ids,
            runtime_state=runtime_state,
            predicted_selected_hot=predicted_selected_hot,
            policy_metadata=policy_metadata,
        )
        predicted_warm_stage_ids_after = tuple(predicted_selected_hot + tuple(stage for stage in planned_preloads if stage not in predicted_selected_hot))
        fallback_reason = None
        if not estimate.fully_calibrated:
            fallback_reason = (
                "No fully calibrated manifest was available; resident scheduler selected the best "
                f"objective-backed plan with uncalibrated stages: {', '.join(estimate.uncalibrated_stage_ids)}"
            )
        if phase_ownership_gate is not None:
            metadata["phase_ownership_gate"] = phase_ownership_gate
            if fallback_reason is None and "fallback_reason" in phase_ownership_gate:
                fallback_reason = str(phase_ownership_gate["fallback_reason"])
        return SchedulerDecision(
            selected_manifest_id=selected_manifest_id,
            score=score,
            estimate=estimate,
            ranking=tuple(
                (item[0].manifest_id, round(-item[2], 6))
                for item in effective_ranking
            ),
            planned_preloads=planned_preloads,
            planned_evictions=planned_evictions,
            predicted_warm_stage_ids_after=predicted_warm_stage_ids_after,
            selected_bundle_kind="resident_set_with_preload" if planned_preloads else "resident_set",
            fallback_reason=fallback_reason,
            selected_manifest_metadata=metadata,
        )

    def _fit_memory_penalty_per_mb(self) -> float:
        ratios: list[float] = []
        for sample in getattr(self.simulator, "_samples", {}).values():
            if sample.latency_ms is None or sample.peak_memory_mb in {None, 0.0}:
                continue
            ratios.append(float(sample.latency_ms) / float(sample.peak_memory_mb))
        for sample in getattr(self.simulator, "_stage_default_samples", {}).values():
            if sample.latency_ms is None or sample.peak_memory_mb in {None, 0.0}:
                continue
            ratios.append(float(sample.latency_ms) / float(sample.peak_memory_mb))
        if not ratios:
            return 0.0
        return float(median(ratios))

    def _objective_for_manifest(
        self,
        *,
        manifest: BenchmarkRunManifest,
        estimate: PlanEstimate,
        runtime_state: RuntimeStateSnapshot,
        policy_metadata: dict[str, object] | None = None,
    ) -> tuple[float, dict[str, object], tuple[str, ...], tuple[str, ...]]:
        preservable_stage_ids = set(infer_warm_preserved_stage_ids(manifest))
        total_profile_benefit_ms = 0.0
        total_future_cache_benefit_ms = 0.0
        total_memory_pressure_cost_ms = 0.0
        stage_tuning: dict[str, object] = {}
        resident_decisions: dict[str, object] = {}
        keep_resident_stage_ids: list[str] = []
        planned_evictions: list[str] = []
        for stage_estimate in estimate.stage_estimates:
            tuning = self._select_stage_tuning(
                workload_id=manifest.workload_id,
                stage_estimate=stage_estimate,
            )
            if tuning is not None:
                stage_tuning[stage_estimate.stage_id] = tuning["metadata"]
                total_profile_benefit_ms += tuning["benefit_ms"]
            resident_decision = self._resident_decision(
                manifest_workload_id=manifest.workload_id,
                stage_estimate=stage_estimate,
                runtime_state=runtime_state,
                stage_is_preservable=stage_estimate.stage_id in preservable_stage_ids,
            )
            resident_decisions[stage_estimate.stage_id] = resident_decision
            total_future_cache_benefit_ms += resident_decision["future_cache_benefit_ms"]
            total_memory_pressure_cost_ms += resident_decision["memory_pressure_cost_ms"]
            if resident_decision["keep_resident"]:
                keep_resident_stage_ids.append(stage_estimate.stage_id)
            else:
                planned_evictions.append(stage_estimate.stage_id)
        objective_ms = (
            float(estimate.total_latency_ms)
            - total_profile_benefit_ms
            - total_future_cache_benefit_ms
            + total_memory_pressure_cost_ms
        )
        metadata = {
            "stage_tuning": stage_tuning,
            "resident_decisions": resident_decisions,
            "cache_scheduler_terms": {
                "base_total_latency_ms": float(estimate.total_latency_ms),
                "profile_benefit_ms": round(total_profile_benefit_ms, 6),
                "future_cache_benefit_ms": round(total_future_cache_benefit_ms, 6),
                "memory_pressure_cost_ms": round(total_memory_pressure_cost_ms, 6),
                "objective_ms": round(objective_ms, 6),
            },
        }
        large_workload_control = self._large_workload_control_metadata(
            manifest=manifest,
            stage_tuning=stage_tuning,
            resident_decisions=resident_decisions,
        )
        if large_workload_control is not None:
            metadata["large_workload_control"] = large_workload_control
        if self.sparse_controller_bank is not None:
            metadata["sparse_profile_gate"] = {
                "sparse_profile_ids": list(self.sparse_controller_bank.sparse_profile_ids),
                "full_profile_family_count": self.sparse_controller_bank.full_profile_family_count,
                "sparse_profile_family_count": self.sparse_controller_bank.sparse_profile_family_count,
                "profile_family_reduction_ratio": self.sparse_controller_bank.profile_family_reduction_ratio,
                "exact_winner_match_rate": self.sparse_controller_bank.exact_winner_match_rate,
            }
        return objective_ms, metadata, tuple(planned_evictions), tuple(keep_resident_stage_ids)

    def _lease_state_for(self, runtime_state: RuntimeStateSnapshot, stage_id: str) -> dict[str, object]:
        stage_state = runtime_state.warm_stage_state_for_record(stage_id)
        if stage_state is None:
            return {
                "lease_state": "cold_start",
                "lease_age_ms": 0.0,
            }
        return {
            "lease_state": stage_state.warm_state,
            "lease_age_ms": float(stage_state.residency_age_ms),
        }

    def _queue_repeat_density(self, *, runtime_state: RuntimeStateSnapshot, workload_id: str) -> float:
        queue_workload_ids = runtime_state.queue_workload_ids
        if not queue_workload_ids:
            return 0.0
        repeat_count = sum(1 for queue_workload_id in queue_workload_ids if queue_workload_id == workload_id)
        if repeat_count <= 0:
            return 0.0
        return float(repeat_count) / float(len(queue_workload_ids))

    def _select_stage_tuning(
        self,
        *,
        workload_id: str,
        stage_estimate: StageEstimate,
    ) -> dict[str, object] | None:
        stage_id = stage_estimate.stage_id
        best_metadata: dict[str, object] = {}
        total_benefit_ms = 0.0
        allowed_tuning = (
            self.stream_validation_bank.allowed_tuning_by_workload_stage.get(workload_id, {}).get(stage_id)
        )
        validation_enabled = bool(self.stream_validation_bank.allowed_tuning_by_workload_stage)
        if allowed_tuning is not None and not isinstance(allowed_tuning, dict):
            raise TypeError(
                f"Malformed stream validation entry for workload={workload_id!r} stage={stage_id!r}"
            )
        thread_curves = self.curve_bank.cpu_thread_speedups_by_stage.get(stage_id, {})
        if thread_curves and stage_estimate.backend == "cpu":
            thread_count, speedup = max(thread_curves.items(), key=lambda item: item[1])
            if (
                float(speedup) > 1.0
                and (
                    not validation_enabled
                    or (
                        allowed_tuning is not None
                        and int(thread_count) == int(allowed_tuning.get("num_cpu_threads", -1))
                    )
                )
            ):
                benefit_ms = float(stage_estimate.latency_ms) * (1.0 - (1.0 / float(speedup)))
                total_benefit_ms += benefit_ms
                best_metadata["num_cpu_threads"] = int(thread_count)
                best_metadata["selected_thread_speedup"] = round(float(speedup), 6)
        cache_curves = self.curve_bank.cpu_cache_speedups_by_stage.get(stage_id, {})
        if cache_curves and stage_estimate.backend == "cpu":
            cache_state, speedup = max(cache_curves.items(), key=lambda item: item[1])
            if (
                cache_state != "nocache"
                and float(speedup) > 1.0
                and (
                    not validation_enabled
                    or (
                        allowed_tuning is not None
                        and str(cache_state) == str(allowed_tuning.get("selected_cache_state", ""))
                    )
                )
            ):
                benefit_ms = float(stage_estimate.latency_ms) * (1.0 - (1.0 / float(speedup)))
                total_benefit_ms += benefit_ms
                best_metadata["selected_cache_state"] = str(cache_state)
                best_metadata["cache_dir"] = self._cache_dir_for_stage(stage_id)
                best_metadata["disable_cache"] = False
                best_metadata["selected_cache_speedup"] = round(float(speedup), 6)
        npu_cache_curves = self.curve_bank.npu_cache_speedups_by_stage.get(stage_id, {})
        if npu_cache_curves and stage_estimate.backend == "npu":
            cache_state, speedup = max(npu_cache_curves.items(), key=lambda item: item[1])
            if (
                cache_state != "nocache"
                and float(speedup) > 1.0
                and (
                    not validation_enabled
                    or (
                        allowed_tuning is not None
                        and str(cache_state) == str(allowed_tuning.get("selected_cache_state", ""))
                    )
                )
            ):
                benefit_ms = float(stage_estimate.latency_ms) * (1.0 - (1.0 / float(speedup)))
                total_benefit_ms += benefit_ms
                best_metadata["selected_cache_state"] = str(cache_state)
                best_metadata["cache_dir"] = self._cache_dir_for_stage(stage_id)
                best_metadata["disable_cache"] = False
                best_metadata["selected_cache_speedup"] = round(float(speedup), 6)
        npu_combo_curves = self.curve_bank.npu_htp_vtcm_combo_speedups_by_stage.get(stage_id, {})
        combo_surface_exists = self.npu_combo_bank is not None and stage_id in self.npu_combo_bank.best_combo_by_stage
        if npu_combo_curves and stage_estimate.backend == "npu":
            (htp_mode, vtcm_size_mb), speedup = max(npu_combo_curves.items(), key=lambda item: item[1])
            if (
                not validation_enabled
                or (
                    allowed_tuning is None
                    or (
                        (
                            "selected_htp_mode" not in allowed_tuning
                            or str(htp_mode) == str(allowed_tuning.get("selected_htp_mode"))
                        )
                        and (
                            "selected_vtcm_size_mb" not in allowed_tuning
                            or int(vtcm_size_mb) == int(allowed_tuning.get("selected_vtcm_size_mb", -1))
                        )
                    )
                )
            ):
                benefit_ms = 0.0
                if float(speedup) > 1.0:
                    benefit_ms = float(stage_estimate.latency_ms) * (1.0 - (1.0 / float(speedup)))
                total_benefit_ms += benefit_ms
                env_exports = dict(best_metadata.get("env_exports", {}))
                env_exports[HTP_ENV_NAME] = str(htp_mode)
                env_exports[VTCM_ENV_NAME] = str(int(vtcm_size_mb))
                best_metadata["env_exports"] = env_exports
                best_metadata["selected_htp_mode"] = str(htp_mode)
                best_metadata["selected_vtcm_size_mb"] = int(vtcm_size_mb)
                best_metadata["selected_npu_combo_speedup"] = round(float(speedup), 6)
                best_metadata["selected_combo_surface_status"] = (
                    "improving" if float(speedup) > 1.0 else "flat"
                )
                if combo_surface_exists and self.npu_combo_bank is not None:
                    best_metadata["combo_report_path"] = self.npu_combo_bank.report_path_by_stage[stage_id]
        else:
            htp_curves = self.curve_bank.npu_htp_speedups_by_stage.get(stage_id, {})
            if htp_curves and stage_estimate.backend == "npu":
                htp_mode, speedup = max(htp_curves.items(), key=lambda item: item[1])
                if (
                    float(speedup) > 1.0
                    and (
                        not validation_enabled
                        or (
                            allowed_tuning is None
                            or (
                                "selected_htp_mode" not in allowed_tuning
                                or str(htp_mode) == str(allowed_tuning.get("selected_htp_mode"))
                            )
                        )
                    )
                ):
                    benefit_ms = float(stage_estimate.latency_ms) * (1.0 - (1.0 / float(speedup)))
                    total_benefit_ms += benefit_ms
                    env_exports = dict(best_metadata.get("env_exports", {}))
                    env_exports[HTP_ENV_NAME] = str(htp_mode)
                    best_metadata["env_exports"] = env_exports
                    best_metadata["selected_htp_mode"] = str(htp_mode)
                    best_metadata["selected_htp_speedup"] = round(float(speedup), 6)
                    best_metadata["selected_profile_family_id"] = f"measured_npu_htp_{str(htp_mode)}"
            vtcm_curves = self.curve_bank.npu_vtcm_speedups_by_stage.get(stage_id, {})
            if vtcm_curves and stage_estimate.backend == "npu":
                vtcm_size_mb, speedup = max(vtcm_curves.items(), key=lambda item: item[1])
                if (
                    int(vtcm_size_mb) > 0
                    and float(speedup) > 1.0
                    and (
                        not validation_enabled
                        or (
                            allowed_tuning is not None
                            and int(vtcm_size_mb) == int(allowed_tuning.get("selected_vtcm_size_mb", -1))
                        )
                    )
                ):
                    benefit_ms = float(stage_estimate.latency_ms) * (1.0 - (1.0 / float(speedup)))
                    total_benefit_ms += benefit_ms
                    env_exports = dict(best_metadata.get("env_exports", {}))
                    env_exports[VTCM_ENV_NAME] = str(int(vtcm_size_mb))
                    best_metadata["env_exports"] = env_exports
                    best_metadata["selected_vtcm_size_mb"] = int(vtcm_size_mb)
                    best_metadata["selected_vtcm_speedup"] = round(float(speedup), 6)
        if stage_estimate.backend == "npu" and stage_id == "gemma1b.npu" and not best_metadata:
            if not combo_surface_exists or self.npu_combo_bank is None:
                best_metadata["selected_profile_family_id"] = "missing_gemma1b_npu_combo_surface"
                best_metadata["selected_combo_surface_status"] = "missing"
                best_metadata["fallback_reason"] = (
                    "No measured gemma1b.npu HTP/VTCM combo surface exists; scheduler failed open "
                    "to ungated NPU execution."
                )
            else:
                best_mode, best_vtcm_size_mb = self.npu_combo_bank.best_combo_by_stage[stage_id]
                best_speedup = self.npu_combo_bank.best_speedup_by_stage[stage_id]
                best_metadata["env_exports"] = {
                    HTP_ENV_NAME: str(best_mode),
                    VTCM_ENV_NAME: str(int(best_vtcm_size_mb)),
                }
                best_metadata["selected_htp_mode"] = str(best_mode)
                best_metadata["selected_vtcm_size_mb"] = int(best_vtcm_size_mb)
                best_metadata["selected_npu_combo_speedup"] = round(float(best_speedup), 6)
                best_metadata["selected_combo_surface_status"] = (
                    "improving" if float(best_speedup) > 1.0 else "flat"
                )
                best_metadata["combo_report_path"] = self.npu_combo_bank.report_path_by_stage[stage_id]
        if not best_metadata:
            return None
        if "selected_cache_state" in best_metadata and best_metadata["selected_cache_state"] != "nocache":
            best_metadata["selected_profile_family_id"] = "measured_cpu_cache_warm"
        elif "selected_htp_mode" in best_metadata and "selected_vtcm_size_mb" in best_metadata:
            best_metadata["selected_profile_family_id"] = "measured_npu_htp_vtcm_combo"
        elif "selected_htp_mode" in best_metadata:
            best_metadata["selected_profile_family_id"] = "measured_npu_htp"
        elif "selected_vtcm_size_mb" in best_metadata and int(best_metadata["selected_vtcm_size_mb"]) > 0:
            best_metadata["selected_profile_family_id"] = "measured_npu_vtcm_8mb"
        else:
            best_metadata["selected_profile_family_id"] = "doc_modeled_cache_hot"
        return {"metadata": best_metadata, "benefit_ms": round(total_benefit_ms, 6)}

    def _large_workload_control_metadata(
        self,
        *,
        manifest: BenchmarkRunManifest,
        stage_tuning: dict[str, object],
        resident_decisions: dict[str, object],
    ) -> dict[str, object] | None:
        if len(manifest.stages) < 2:
            return None
        response_stage_id = manifest.stages[-1].stage_id
        if response_stage_id != "gemma1b.npu":
            return None
        response_resident = resident_decisions.get(response_stage_id)
        if not isinstance(response_resident, dict):
            raise ValueError(
                f"Missing resident decision for large Gemma1B response stage: {response_stage_id}"
            )
        response_tuning = stage_tuning.get(response_stage_id)
        if not isinstance(response_tuning, dict):
            raise ValueError(
                f"Missing stage tuning metadata for large Gemma1B response stage: {response_stage_id}"
            )
        return {
            "workload_class": "gemma1b_large_response",
            "response_stage_id": response_stage_id,
            "lease_state": response_resident["lease_state"],
            "lease_action": response_resident["lease_action"],
            "lease_margin_ms": response_resident["lease_margin_ms"],
            "lease_horizon_requests": response_resident["lease_horizon_requests"],
            "npu_combo_active": "selected_htp_mode" in response_tuning and "selected_vtcm_size_mb" in response_tuning,
            "selected_htp_mode": response_tuning.get("selected_htp_mode"),
            "selected_vtcm_size_mb": response_tuning.get("selected_vtcm_size_mb"),
            "selected_npu_combo_speedup": response_tuning.get("selected_npu_combo_speedup"),
            "selected_combo_surface_status": response_tuning.get("selected_combo_surface_status"),
        }

    def _resident_decision(
        self,
        *,
        manifest_workload_id: str,
        stage_estimate: StageEstimate,
        runtime_state: RuntimeStateSnapshot,
        stage_is_preservable: bool,
    ) -> dict[str, object]:
        lease_state = self._lease_state_for(runtime_state, stage_estimate.stage_id)
        lease_age_ms = float(lease_state["lease_age_ms"])
        upcoming_positions = [
            index
            for index, stage_id in enumerate(runtime_state.upcoming_stage_ids)
            if stage_id == stage_estimate.stage_id
        ]
        total_upcoming = len(runtime_state.upcoming_stage_ids)
        reuse_density = (float(len(upcoming_positions)) / float(total_upcoming)) if total_upcoming > 0 else 0.0
        next_reuse_index = upcoming_positions[0] if upcoming_positions else None
        reuse_span = (
            upcoming_positions[-1] - upcoming_positions[0] if len(upcoming_positions) >= 2 else 0
        )
        warm_value_ms = self.estimate_stage_warm_value_ms(stage_estimate.stage_id)
        if stage_is_preservable:
            horizon_factor = 1.0 / (1.0 + float(next_reuse_index)) if next_reuse_index is not None else 0.0
            future_cache_benefit_ms = float(warm_value_ms) * reuse_density * horizon_factor
            future_cache_benefit_ms += min(float(runtime_state.bounded_slack_ms), float(warm_value_ms)) * 0.05
            lease_decay_factor = max(
                0.25,
                1.0 / (1.0 + lease_age_ms / max(25.0, float(warm_value_ms))),
            )
            future_cache_benefit_ms *= lease_decay_factor
        else:
            future_cache_benefit_ms = 0.0
            lease_decay_factor = 1.0
        queue_repeat_density = self._queue_repeat_density(
            runtime_state=runtime_state,
            workload_id=manifest_workload_id,
        )
        queue_repeat_bonus_ms = float(warm_value_ms) * queue_repeat_density * 0.05
        if queue_repeat_bonus_ms > 0.0:
            future_cache_benefit_ms += queue_repeat_bonus_ms * lease_decay_factor
        if runtime_state.memory_headroom_mb is None:
            memory_pressure_cost_ms = 0.0
        else:
            projected_resident_memory_mb = (
                float(runtime_state.resident_memory_mb) + float(stage_estimate.peak_memory_mb)
            )
            overflow_mb = max(0.0, projected_resident_memory_mb - float(runtime_state.memory_headroom_mb))
            memory_pressure_cost_ms = overflow_mb * self.memory_penalty_per_mb
        queue_pressure_cost_ms = max(0.0, float(runtime_state.queue_depth) - 1.0) * 5.0
        thermal_pressure_cost_ms = max(0.0, 1.0 - float(runtime_state.thermal_headroom)) * 40.0
        age_pressure_cost_ms = max(0.0, lease_age_ms - max(25.0, float(warm_value_ms) * 0.1)) * 0.02
        pressure_cost_ms = (
            memory_pressure_cost_ms + queue_pressure_cost_ms + thermal_pressure_cost_ms + age_pressure_cost_ms
        )
        lease_margin_ms = future_cache_benefit_ms - pressure_cost_ms
        keep_resident = stage_is_preservable and lease_margin_ms > 0.0
        if not keep_resident:
            lease_action = "evict"
        elif lease_age_ms <= max(25.0, float(warm_value_ms) * 0.1):
            lease_action = "hold"
        else:
            lease_action = "renew"
        return {
            "lease_state": lease_state["lease_state"],
            "warm_value_ms": round(float(warm_value_ms), 6),
            "lease_age_ms": round(lease_age_ms, 6),
            "lease_horizon_requests": int(next_reuse_index + 1) if next_reuse_index is not None else 0,
            "reuse_span_requests": int(reuse_span),
            "reuse_density": round(reuse_density, 6),
            "queue_repeat_density": round(queue_repeat_density, 6),
            "queue_repeat_bonus_ms": round(queue_repeat_bonus_ms, 6),
            "future_cache_benefit_ms": round(future_cache_benefit_ms, 6),
            "lease_decay_factor": round(lease_decay_factor, 6),
            "memory_pressure_cost_ms": round(memory_pressure_cost_ms, 6),
            "queue_pressure_cost_ms": round(queue_pressure_cost_ms, 6),
            "thermal_pressure_cost_ms": round(thermal_pressure_cost_ms, 6),
            "age_pressure_cost_ms": round(age_pressure_cost_ms, 6),
            "pressure_cost_ms": round(pressure_cost_ms, 6),
            "lease_margin_ms": round(lease_margin_ms, 6),
            "lease_action": lease_action,
            "keep_resident": keep_resident,
        }

    def _plan_resident_preloads(
        self,
        *,
        manifest: BenchmarkRunManifest,
        selected_stage_ids: tuple[str, ...],
        runtime_state: RuntimeStateSnapshot,
        predicted_selected_hot: tuple[str, ...],
        policy_metadata: dict[str, object] | None = None,
    ) -> tuple[str, ...]:
        if self._validation_enabled():
            return ()
        policy_metadata = policy_metadata or {}
        min_queue_depth = int(policy_metadata.get("preload_min_queue_depth", 0))
        min_thermal_headroom = float(policy_metadata.get("preload_min_thermal_headroom", 0.0))
        min_net_benefit_ms = float(policy_metadata.get("preload_min_net_benefit_ms", 0.0))
        queue_repeat_density = self._queue_repeat_density(
            runtime_state=runtime_state,
            workload_id=manifest.workload_id,
        )
        repeat_horizon_discount = max(0.0, 1.0 - queue_repeat_density)
        if runtime_state.queue_depth < min_queue_depth:
            return ()
        if runtime_state.thermal_headroom < min_thermal_headroom:
            return ()
        if runtime_state.queue_depth >= 3 and runtime_state.thermal_headroom < 0.55:
            return ()
        effective_hot = set(runtime_state.effective_hot_stage_ids())
        effective_hot.update(predicted_selected_hot)
        max_hot_age_ms = max(
            (
                float(stage_state.residency_age_ms)
                for stage_state in runtime_state.warm_stage_states
                if stage_state.stage_id in effective_hot
            ),
            default=0.0,
        )
        future_candidates = [
            stage_id
            for stage_id in runtime_state.upcoming_stage_ids
            if stage_id not in effective_hot and stage_id not in selected_stage_ids
        ]
        remaining_headroom_mb = None if runtime_state.memory_headroom_mb is None else max(
            0.0,
            float(runtime_state.memory_headroom_mb) - float(runtime_state.resident_memory_mb),
        )
        ranked_candidates: list[tuple[str, float, float]] = []
        for stage_id in dict.fromkeys(future_candidates):
            stage_memory_mb = self._stage_memory_mb(stage_id)
            projected_overflow = 0.0
            if remaining_headroom_mb is not None and stage_memory_mb > remaining_headroom_mb:
                projected_overflow = stage_memory_mb - remaining_headroom_mb
            memory_cost_ms = projected_overflow * self.memory_penalty_per_mb
            future_benefit_ms = self.estimate_stage_warm_value_ms(stage_id) * self._reuse_density(
                stage_id=stage_id,
                upcoming_stage_ids=runtime_state.upcoming_stage_ids,
            )
            future_benefit_ms *= repeat_horizon_discount
            lease_decay_factor = max(
                0.25,
                1.0 / (1.0 + max_hot_age_ms / max(25.0, self.estimate_stage_warm_value_ms(stage_id) or 25.0)),
            )
            future_benefit_ms *= lease_decay_factor
            net_benefit_ms = future_benefit_ms - memory_cost_ms
            if net_benefit_ms >= min_net_benefit_ms and net_benefit_ms > 0.0:
                ranked_candidates.append((stage_id, net_benefit_ms, stage_memory_mb))
        ranked_candidates.sort(key=lambda item: item[1], reverse=True)
        planned_preloads: list[str] = []
        for stage_id, _net_benefit_ms, stage_memory_mb in ranked_candidates:
            if remaining_headroom_mb is not None and stage_memory_mb > remaining_headroom_mb:
                continue
            planned_preloads.append(stage_id)
            if remaining_headroom_mb is not None:
                remaining_headroom_mb -= stage_memory_mb
        return tuple(planned_preloads)

    def _reuse_density(self, *, stage_id: str, upcoming_stage_ids: tuple[str, ...]) -> float:
        total_upcoming = len(upcoming_stage_ids)
        if total_upcoming == 0:
            return 0.0
        return float(sum(1 for candidate in upcoming_stage_ids if candidate == stage_id)) / float(total_upcoming)

    def _stage_memory_mb(self, stage_id: str) -> float:
        candidate_values: list[float] = []
        for (sample_stage_id, _, _), sample in getattr(self.simulator, "_samples", {}).items():
            if sample_stage_id != stage_id or sample.peak_memory_mb is None:
                continue
            candidate_values.append(float(sample.peak_memory_mb))
        for (sample_stage_id, _), sample in getattr(self.simulator, "_stage_default_samples", {}).items():
            if sample_stage_id != stage_id or sample.peak_memory_mb is None:
                continue
            candidate_values.append(float(sample.peak_memory_mb))
        if not candidate_values:
            return 0.0
        return max(candidate_values)

    def _cache_dir_for_stage(self, stage_id: str) -> str:
        return f"{DEFAULT_CACHE_ROOT}/{stage_id.replace('.', '_')}"
