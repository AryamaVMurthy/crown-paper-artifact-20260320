"""Simple hybrid analytic + calibrated simulator for KnobPilot-Edge."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot
from stage.models import StageDefinition
from variant_catalog.catalog import StageVariant

DEFAULT_CALIBRATION_VARIANT_ID = "__stage_default__"
DEFAULT_STAGE_VARIANTS = {
    "fastvlm.cpu": "fastvlm.img512.tokens96.frames1",
    "fastvlm.npu": "fastvlm.img512.tokens96.frames1",
    "gemma1b.cpu": "gemma.greedy.ctx1024.out32",
    "gemma1b.npu": "gemma.greedy.ctx1024.out32",
    "gemma270.cpu": "gemma.greedy.ctx1024.out32",
    "gemma270.npu": "gemma.greedy.ctx1024.out32",
    "embeddinggemma.cpu": "embedding.topk8.rerank4.chunk256",
    "embeddinggemma.gpu": "embedding.topk8.rerank4.chunk256",
    "whisper.cpu": "whisper.chunk1.overlap_small",
    "whisper.npu": "whisper.chunk1.overlap_small",
}


@dataclass(frozen=True)
class CalibrationSample:
    stage_id: str
    backend: str
    variant_id: str = DEFAULT_CALIBRATION_VARIANT_ID
    measurement_kind: str = "stage_total_latency_ms"
    latency_ms: float | None = None
    peak_memory_mb: float | None = None
    transfer_mb: float | None = None
    quality_score: float | None = None
    cold_load_penalty_ms: float | None = None
    source: str = ""
    energy_mj: float | None = None
    mean_power_mw: float | None = None


@dataclass(frozen=True)
class StageEstimate:
    stage_id: str
    variant_id: str
    backend: str
    latency_ms: float
    peak_memory_mb: float
    transfer_mb: float
    quality_score: float
    cold_load_penalty_ms: float
    kv_cache_mb: float
    calibration_source: str | None = None
    provenance_kind: str = "analytic_only"


@dataclass(frozen=True)
class PlanEstimate:
    total_latency_ms: float
    peak_memory_mb: float
    total_transfer_mb: float
    quality_score: float
    stage_estimates: tuple[StageEstimate, ...]
    fully_calibrated: bool
    uncalibrated_stage_ids: tuple[str, ...]
    evidence_sources: tuple[str, ...]


class HybridSimulator:
    """Calibrated lookup table with lightweight analytic fallbacks."""

    def __init__(self) -> None:
        self._samples: dict[tuple[str, str, str], CalibrationSample] = {}
        self._stage_default_samples: dict[tuple[str, str], CalibrationSample] = {}
        self._warm_total_samples: dict[tuple[str, str, str], CalibrationSample] = {}
        self._proxy_samples: dict[tuple[str, str, str, str], CalibrationSample] = {}
        self._proxy_stage_scale: dict[tuple[str, str, str], float] = {}

    def fit(self, samples: Iterable[CalibrationSample]) -> None:
        self._samples = {}
        self._stage_default_samples = {}
        self._warm_total_samples = {}
        self._proxy_samples = {}
        proxy_scales: dict[tuple[str, str, str], list[float]] = {}
        for sample in samples:
            if sample.measurement_kind == "stage_total_latency_ms":
                self._samples[(sample.stage_id, sample.variant_id, sample.backend)] = sample
                if sample.variant_id == DEFAULT_CALIBRATION_VARIANT_ID:
                    self._stage_default_samples[(sample.stage_id, sample.backend)] = sample
                continue
            if sample.measurement_kind == "warm_stage_total_latency_ms":
                self._warm_total_samples[(sample.stage_id, sample.variant_id, sample.backend)] = sample
                continue
            self._proxy_samples[
                (sample.stage_id, sample.variant_id, sample.backend, sample.measurement_kind)
            ] = sample
            stage = StageDefinition(
                stage_id=sample.stage_id,
                family=_family_from_stage_id(sample.stage_id),
                backend=sample.backend,
                description="proxy-calibration",
            )
            variant = _default_variant_from_sample(sample)
            analytic_latency, _, _, _ = _analytic_estimate(stage=stage, variant=variant)
            if sample.latency_ms is not None and analytic_latency > 0.0:
                proxy_scales.setdefault(
                    (sample.stage_id, sample.backend, sample.measurement_kind), []
                ).append(sample.latency_ms / analytic_latency)
        self._proxy_stage_scale = {
            key: sum(values) / len(values) for key, values in proxy_scales.items() if values
        }

    def estimate_latency_proxy(
        self,
        *,
        stage: StageDefinition,
        variant: StageVariant,
        measurement_kind: str,
    ) -> tuple[float, str | None]:
        exact_sample = self._proxy_samples.get(
            (stage.stage_id, variant.variant_id, stage.backend, measurement_kind)
        )
        if exact_sample is not None and exact_sample.latency_ms is not None:
            return exact_sample.latency_ms, exact_sample.source or None

        analytic_latency, _, _, _ = _analytic_estimate(stage=stage, variant=variant)
        scale = self._proxy_stage_scale.get((stage.stage_id, stage.backend, measurement_kind))
        if scale is not None:
            return analytic_latency * scale, f"proxy-scale:{measurement_kind}"
        return analytic_latency, None

    def estimate_stage(
        self,
        stage: StageDefinition,
        variant: StageVariant,
        runtime_state: RuntimeStateSnapshot,
    ) -> StageEstimate:
        effective_hot_stage_ids = runtime_state.effective_hot_stage_ids()
        warm_total_sample = self._warm_total_samples.get(
            (stage.stage_id, variant.variant_id, stage.backend)
        )
        if warm_total_sample is None:
            warm_total_sample = self._warm_total_samples.get(
                (stage.stage_id, DEFAULT_CALIBRATION_VARIANT_ID, stage.backend)
            )
        analytic_latency, analytic_memory, analytic_transfer, analytic_quality = _analytic_estimate(
            stage=stage,
            variant=variant,
        )
        sample = self._samples.get((stage.stage_id, variant.variant_id, stage.backend))
        exact_stage_total_sample = sample is not None
        provenance_kind = "analytic_only"
        if sample is None:
            sample = self._stage_default_samples.get((stage.stage_id, stage.backend))
        if sample is not None:
            base_latency = analytic_latency if sample.latency_ms is None else sample.latency_ms
            base_memory = analytic_memory if sample.peak_memory_mb is None else sample.peak_memory_mb
            base_transfer = analytic_transfer if sample.transfer_mb is None else sample.transfer_mb
            base_quality = analytic_quality if sample.quality_score is None else sample.quality_score
            provenance_kind = "exact_stage_total" if exact_stage_total_sample else "stage_default"
        else:
            base_latency = analytic_latency
            base_memory = analytic_memory
            base_transfer = analytic_transfer
            base_quality = analytic_quality

        calibration_source = (sample.source or None) if sample is not None else None
        if not exact_stage_total_sample:
            scaled_latency, scaled_source = self._estimate_scaled_stage_latency(stage=stage, variant=variant)
            if scaled_latency is not None:
                base_latency = scaled_latency
                if calibration_source is not None and scaled_source is not None:
                    calibration_source = f"{calibration_source}|proxy:{scaled_source}"
                elif scaled_source is not None:
                    calibration_source = scaled_source
                provenance_kind = "stage_default_with_proxy" if sample is not None else "proxy_only"

        if stage.stage_id in effective_hot_stage_ids and warm_total_sample is not None:
            total_latency = warm_total_sample.latency_ms if warm_total_sample.latency_ms is not None else base_latency
            if warm_total_sample.source:
                calibration_source = warm_total_sample.source
            provenance_kind = "warm_stage_total"
            cold_load_penalty_ms = 0.0
            base_latency = total_latency
        elif stage.stage_id in effective_hot_stage_ids:
            cold_load_penalty_ms = 0.0
        elif sample is not None and sample.cold_load_penalty_ms is not None:
            cold_load_penalty_ms = sample.cold_load_penalty_ms
        else:
            cold_load_penalty_ms = 20.0
        queue_pressure_penalty = max(0.0, runtime_state.queue_depth - 1) * 5.0
        thermal_penalty = max(0.0, 1.0 - runtime_state.thermal_headroom) * 40.0
        # Stream-reset penalty for CPU VLM stages under stream disturbance.
        # Corrects for two compounding effects:
        #   1. Simulator miscalibration: simulator predicts CPU cold=4847ms but actual
        #      isolated reset = 5640ms, NPU cold=5803ms but actual = 5637ms (956ms gap).
        #   2. Stream-disturbance overhead: CPU incurs ~310ms extra at reset steps in
        #      a live stream (XNNPACK cache rebuild while stream context is active).
        # Total correction = 956 (miscalibration gap) + 310 (stream overhead) + 200 (margin).
        # Oracle data confirms: NPU wins 8/9 oracle flips at stream-reset steps.
        stream_reset_penalty = (
            1200.0
            if (
                runtime_state.is_stream_reset
                and stage.backend == "cpu"
                and stage.stage_id.startswith("fastvlm.")
            )
            else 0.0
        )
        kv_cache_mb = _estimate_kv_cache_mb(stage=stage, variant=variant)

        return StageEstimate(
            stage_id=stage.stage_id,
            variant_id=variant.variant_id,
            backend=stage.backend,
            latency_ms=base_latency + cold_load_penalty_ms + queue_pressure_penalty + thermal_penalty + stream_reset_penalty,
            peak_memory_mb=base_memory + kv_cache_mb,
            transfer_mb=base_transfer,
            quality_score=min(1.0, base_quality),
            cold_load_penalty_ms=cold_load_penalty_ms,
            kv_cache_mb=kv_cache_mb,
            calibration_source=calibration_source,
            provenance_kind=provenance_kind,
        )

    def _estimate_scaled_stage_latency(
        self,
        *,
        stage: StageDefinition,
        variant: StageVariant,
    ) -> tuple[float | None, str | None]:
        has_proxy_support = (stage.stage_id, stage.backend, "ttft_ms") in self._proxy_stage_scale or (
            stage.stage_id,
            variant.variant_id,
            stage.backend,
            "ttft_ms",
        ) in self._proxy_samples
        if not has_proxy_support:
            return None, None
        default_variant_id = DEFAULT_STAGE_VARIANTS.get(stage.stage_id)
        if default_variant_id is None:
            return None, None
        default_sample = self._stage_default_samples.get((stage.stage_id, stage.backend))
        if default_sample is None or default_sample.latency_ms is None:
            return None, None
        default_variant = StageVariant(
            variant_id=default_variant_id,
            family=stage.family,
            knobs=variant.knobs if variant.variant_id == default_variant_id else {},
            quality_prior=variant.quality_prior,
        )
        if variant.variant_id != default_variant_id:
            default_variant = _default_variant_for_stage(stage=stage, variant_id=default_variant_id)
        default_proxy, _ = self.estimate_latency_proxy(
            stage=stage,
            variant=default_variant,
            measurement_kind="ttft_ms",
        )
        current_proxy, current_source = self.estimate_latency_proxy(
            stage=stage,
            variant=variant,
            measurement_kind="ttft_ms",
        )
        if default_proxy <= 0.0:
            return None, None
        return default_sample.latency_ms * (current_proxy / default_proxy), current_source

    def estimate_plan(
        self,
        manifest: BenchmarkRunManifest,
        registry: dict[str, StageDefinition],
        catalog: object,
        runtime_state: RuntimeStateSnapshot,
    ) -> PlanEstimate:
        stage_estimates: list[StageEstimate] = []
        total_latency_ms = 0.0
        peak_memory_mb = 0.0
        total_transfer_mb = 0.0
        quality_scores: list[float] = []
        previous_backend: str | None = None

        for stage_spec in manifest.stages:
            stage = registry[stage_spec.stage_id]
            variant = catalog.get(stage_spec.variant_id)
            estimate = self.estimate_stage(stage=stage, variant=variant, runtime_state=runtime_state)
            handoff_penalty_ms = 0.0
            if previous_backend is not None and previous_backend != estimate.backend:
                handoff_penalty_ms = 8.0 + estimate.transfer_mb * 0.4
            total_latency_ms += estimate.latency_ms + handoff_penalty_ms
            total_transfer_mb += estimate.transfer_mb
            peak_memory_mb = max(peak_memory_mb, estimate.peak_memory_mb)
            quality_scores.append(estimate.quality_score)
            stage_estimates.append(estimate)
            previous_backend = estimate.backend

        uncalibrated_stage_ids = tuple(
            estimate.stage_id
            for estimate in stage_estimates
            if estimate.provenance_kind == "analytic_only"
        )
        evidence_sources = tuple(
            sorted(
                {
                    str(estimate.calibration_source)
                    for estimate in stage_estimates
                    if estimate.calibration_source is not None
                }
            )
        )

        quality_score = min(quality_scores) if quality_scores else 0.0
        return PlanEstimate(
            total_latency_ms=round(total_latency_ms, 4),
            peak_memory_mb=round(peak_memory_mb, 4),
            total_transfer_mb=round(total_transfer_mb, 4),
            quality_score=round(quality_score, 4),
            stage_estimates=tuple(stage_estimates),
            fully_calibrated=not uncalibrated_stage_ids,
            uncalibrated_stage_ids=uncalibrated_stage_ids,
            evidence_sources=evidence_sources,
        )


def _analytic_estimate(stage: StageDefinition, variant: StageVariant) -> tuple[float, float, float, float]:
    knobs = variant.knobs
    if stage.family == "fastvlm":
        image_size = float(knobs["image_size"])
        visual_tokens = float(knobs["visual_tokens"])
        backend_scale = {"cpu": 1.0, "gpu": 0.8, "npu": 0.65}[stage.backend]
        latency = ((image_size / 6.0) + (visual_tokens * 1.4)) * backend_scale
        memory = 900.0 + (image_size / 4.0) + (visual_tokens * 1.2)
        transfer = 18.0 + (image_size / 64.0)
    elif stage.family == "gemma":
        beam_width = float(knobs["beam_width"])
        max_output_tokens = float(knobs["max_output_tokens"])
        backend_scale = {"cpu": 1.0, "npu": 0.72}[stage.backend]
        latency = (70.0 + max_output_tokens * 1.6) * beam_width * backend_scale
        memory = 700.0 + max_output_tokens * 2.0 + beam_width * 45.0
        transfer = 2.0 + beam_width * 0.5
    elif stage.family == "whisper":
        chunk_seconds = float(knobs["chunk_seconds"])
        overlap_fraction = float(knobs["overlap_fraction"])
        backend_scale = {"cpu": 1.0, "npu": 0.74}[stage.backend]
        latency = (85.0 + chunk_seconds * 130.0 + overlap_fraction * 70.0) * backend_scale
        memory = 420.0 + chunk_seconds * 60.0
        transfer = 1.0 + chunk_seconds * 0.5
    elif stage.family == "embedding_retrieval":
        top_k = float(knobs["top_k"])
        rerank_depth = float(knobs["rerank_depth"])
        backend_scale = {"cpu": 1.0, "gpu": 0.75}[stage.backend]
        latency = (18.0 + top_k * 2.0 + rerank_depth * 1.5) * backend_scale
        memory = 220.0 + top_k * 8.0 + rerank_depth * 4.0
        transfer = 8.0 + top_k * 0.25
    else:
        latency = 100.0
        memory = 256.0
        transfer = 4.0

    return float(latency), float(memory), float(transfer), float(variant.quality_prior)


def _estimate_kv_cache_mb(stage: StageDefinition, variant: StageVariant) -> float:
    if stage.family != "gemma":
        return 0.0
    max_output_tokens = float(variant.knobs["max_output_tokens"])
    beam_width = float(variant.knobs["beam_width"])
    return round(max_output_tokens * beam_width * 0.75, 4)


def _family_from_stage_id(stage_id: str) -> str:
    if stage_id.startswith("fastvlm."):
        return "fastvlm"
    if stage_id.startswith("gemma"):
        return "gemma"
    if stage_id.startswith("embeddinggemma."):
        return "embedding_retrieval"
    if stage_id.startswith("whisper."):
        return "whisper"
    raise ValueError(f"Unknown stage family for proxy sample stage id {stage_id!r}")


def _default_variant_from_sample(sample: CalibrationSample) -> StageVariant:
    return _default_variant_for_stage(
        stage=StageDefinition(
            stage_id=sample.stage_id,
            family=_family_from_stage_id(sample.stage_id),
            backend=sample.backend,
            description="proxy-calibration",
        ),
        variant_id=sample.variant_id,
    )


def _default_variant_for_stage(*, stage: StageDefinition, variant_id: str) -> StageVariant:
    if stage.family == "fastvlm":
        knobs = {
            "image_size": 512,
            "visual_tokens": int(variant_id.split("tokens")[1].split(".")[0]),
            "frames": 1,
        }
        quality_prior = 0.9
    elif stage.family == "gemma":
        knobs = {
            "decode_mode": "greedy",
            "beam_width": 1,
            "max_output_tokens": 32,
            "context_tokens": 1024,
        }
        quality_prior = 0.85
    elif stage.family == "embedding_retrieval":
        knobs = {"top_k": 8, "rerank_depth": 4, "chunk_tokens": 256}
        quality_prior = 0.85
    elif stage.family == "whisper":
        knobs = {"chunk_seconds": 1.0, "overlap_fraction": 0.1}
        quality_prior = 0.88
    else:
        raise ValueError(f"Unsupported stage family {stage.family!r}")
    return StageVariant(
        variant_id=variant_id,
        family=stage.family,
        knobs=knobs,
        quality_prior=quality_prior,
    )
