"""Structured workload manifests for KnobPilot-Edge."""

from __future__ import annotations

from dataclasses import dataclass, field, replace


@dataclass(frozen=True)
class WarmStageState:
    stage_id: str
    warm_state: str = "cold_start"
    residency_age_ms: float = 0.0
    memory_mb: float | None = None

    def aged(self, delta_ms: float) -> "WarmStageState":
        return replace(self, residency_age_ms=max(0.0, float(self.residency_age_ms) + float(delta_ms)))

    def with_residency_age(self, residency_age_ms: float) -> "WarmStageState":
        return replace(self, residency_age_ms=max(0.0, float(residency_age_ms)))


@dataclass(frozen=True)
class StageExecutionSpec:
    stage_id: str
    variant_id: str


@dataclass(frozen=True)
class RuntimeStateSnapshot:
    queue_depth: int = 0
    thermal_headroom: float = 1.0
    hot_stage_ids: tuple[str, ...] = ()
    warm_stage_states: tuple[WarmStageState, ...] = ()
    preload_inflight_stage_ids: tuple[str, ...] = ()
    upcoming_stage_ids: tuple[str, ...] = ()
    resident_memory_mb: float = 0.0
    memory_headroom_mb: float | None = None
    bounded_slack_ms: float = 0.0
    queue_workload_ids: tuple[str, ...] = ()
    mode: str = "p95"
    is_stream_reset: bool = False

    def effective_hot_stage_ids(self) -> tuple[str, ...]:
        stage_ids = list(self.hot_stage_ids)
        for stage_state in self.warm_stage_states:
            if stage_state.warm_state in {"warm_cache", "warm_resident"} and stage_state.stage_id not in stage_ids:
                stage_ids.append(stage_state.stage_id)
        return tuple(stage_ids)

    def warm_stage_state_for_record(self, stage_id: str) -> WarmStageState | None:
        for stage_state in self.warm_stage_states:
            if stage_state.stage_id == stage_id:
                return stage_state
        if stage_id in self.hot_stage_ids:
            return WarmStageState(stage_id=stage_id, warm_state="warm_resident", residency_age_ms=0.0)
        return None

    def warm_state_for(self, stage_id: str) -> str:
        for stage_state in self.warm_stage_states:
            if stage_state.stage_id == stage_id:
                return stage_state.warm_state
        if stage_id in self.hot_stage_ids:
            return "warm_resident"
        return "cold_start"

    def advance_warm_stage_states(
        self,
        *,
        elapsed_ms: float,
        newly_warmed_stage_ids: tuple[str, ...] = (),
        reset: bool = False,
    ) -> tuple[WarmStageState, ...]:
        if reset:
            return ()
        elapsed_ms = max(0.0, float(elapsed_ms))
        newly_warmed = set(newly_warmed_stage_ids)
        advanced: list[WarmStageState] = []
        seen_stage_ids: set[str] = set()
        for stage_state in self.warm_stage_states:
            if stage_state.stage_id in newly_warmed:
                advanced.append(
                    WarmStageState(
                        stage_id=stage_state.stage_id,
                        warm_state="warm_resident",
                        residency_age_ms=0.0,
                        memory_mb=stage_state.memory_mb,
                    )
                )
            else:
                advanced.append(stage_state.aged(elapsed_ms))
            seen_stage_ids.add(stage_state.stage_id)
        for stage_id in newly_warmed:
            if stage_id not in seen_stage_ids:
                advanced.append(
                    WarmStageState(
                        stage_id=stage_id,
                        warm_state="warm_resident",
                        residency_age_ms=0.0,
                    )
                )
        return tuple(advanced)


@dataclass(frozen=True)
class BenchmarkRunManifest:
    manifest_id: str
    workload_id: str
    stages: tuple[StageExecutionSpec, ...]
    dataset_slice: str = "default"
    seed: int = 17
    warmup_runs: int = 10
    measured_runs: int = 30
    metadata: dict[str, object] = field(default_factory=dict)

    def validate(self, registry: dict[str, object], catalog: object) -> None:
        if not self.stages:
            raise ValueError("Manifest must contain at least one stage")
        for stage in self.stages:
            if stage.stage_id not in registry:
                raise ValueError(f"Stage {stage.stage_id!r} not found in stage registry")
            variant = catalog.get(stage.variant_id)
            stage_definition = registry[stage.stage_id]
            if getattr(stage_definition, "family", None) != variant.family:
                raise ValueError(
                    f"Stage {stage.stage_id!r} is family {stage_definition.family!r}, "
                    f"but variant {stage.variant_id!r} is family {variant.family!r}"
                )
