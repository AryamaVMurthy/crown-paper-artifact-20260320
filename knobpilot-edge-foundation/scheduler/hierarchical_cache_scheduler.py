"""Hierarchical scheduler that routes large measured cache opportunities to resident-window control."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from scheduler.cache_opportunity_profiler import CacheOpportunityProfile, load_cache_opportunity_profile
from scheduler.resident_window_controller import ResidentWindowController, ResidentWindowRecommendation


@dataclass(frozen=True)
class HierarchicalSchedulingRequest:
    workflow_kind: str
    request_count: int
    repeated_stage_id: str | None = None
    num_cpu_threads: int | None = None


@dataclass(frozen=True)
class HierarchicalSchedulingDecision:
    scheduler_kind: str
    recommended_policy: str
    predicted_speedup_vs_baseline: float
    rationale: str
    recommendation: ResidentWindowRecommendation | None = None


class HierarchicalCacheScheduler:
    def __init__(
        self,
        *,
        opportunity_profile: CacheOpportunityProfile,
        resident_window_controller: ResidentWindowController,
        min_resident_window_speedup: float,
    ) -> None:
        self._opportunity_profile = opportunity_profile
        self._resident_window_controller = resident_window_controller
        self._min_resident_window_speedup = min_resident_window_speedup

    @classmethod
    def from_repo_root(
        cls,
        *,
        repo_root: Path,
        min_resident_window_speedup: float = 1.1,
    ) -> "HierarchicalCacheScheduler":
        opportunity_profile = load_cache_opportunity_profile(repo_root=repo_root)
        resident_window_controller = ResidentWindowController.from_surface_path(
            repo_root / "docs" / "reports" / "gemma1b_cpu_service_optimization_surface_20260317" / "surface.json"
        )
        return cls(
            opportunity_profile=opportunity_profile,
            resident_window_controller=resident_window_controller,
            min_resident_window_speedup=min_resident_window_speedup,
        )

    def choose(self, request: HierarchicalSchedulingRequest) -> HierarchicalSchedulingDecision:
        if request.request_count <= 0:
            raise ValueError(f"request_count must be positive, got {request.request_count}")
        if request.workflow_kind == "repeated_service_window":
            if request.repeated_stage_id is None:
                raise ValueError("repeated_service_window requests require repeated_stage_id")
            service_window = self._opportunity_profile.best_service_window_for_stage(request.repeated_stage_id)
            if service_window is not None and service_window.best_speedup_vs_nocache >= self._min_resident_window_speedup:
                recommendation = self._resident_window_controller.recommend(
                    request_count=request.request_count,
                    num_cpu_threads=request.num_cpu_threads,
                )
                return HierarchicalSchedulingDecision(
                    scheduler_kind="resident_window",
                    recommended_policy=recommendation.recommended_policy,
                    predicted_speedup_vs_baseline=recommendation.recommended_speedup_vs_nocache,
                    rationale=(
                        f"Measured resident-window opportunity for {request.repeated_stage_id} "
                        f"meets threshold {self._min_resident_window_speedup:.3f}x."
                    ),
                    recommendation=recommendation,
                )
        return HierarchicalSchedulingDecision(
            scheduler_kind="mixed_manifest",
            recommended_policy="scheduler_support_cache_aware",
            predicted_speedup_vs_baseline=1.0,
            rationale="No qualifying measured resident-window opportunity; use bounded mixed manifest scheduler.",
            recommendation=None,
        )
