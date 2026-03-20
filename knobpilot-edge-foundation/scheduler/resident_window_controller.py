"""Calibration-driven resident-window controller for repeated Gemma1B CPU service."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class ResidentWindowRecommendation:
    request_count: int
    num_cpu_threads: int | None
    recommended_policy: str
    recommended_speedup_vs_nocache: float
    recommended_total_latency_ms: float
    nocache_total_latency_ms: float
    source_report_path: str
    lease_action: str
    lease_margin_ms: float
    lease_horizon_requests: int
    reuse_horizon_requests: float


class ResidentWindowController:
    def __init__(self, rows: tuple[dict[str, object], ...]):
        if not rows:
            raise ValueError("ResidentWindowController requires at least one measured row")
        self._rows = rows

    @classmethod
    def from_surface_path(cls, surface_path: Path) -> "ResidentWindowController":
        payload = json.loads(surface_path.read_text(encoding="utf-8"))
        rows = payload.get("rows")
        if not isinstance(rows, list) or not rows:
            raise ValueError("surface.rows must be a non-empty list")
        return cls(rows=tuple(rows))

    def recommend(
        self,
        *,
        request_count: int,
        num_cpu_threads: int | None,
        queue_depth: int = 0,
        thermal_headroom: float = 1.0,
        resident_memory_mb: float = 0.0,
        memory_headroom_mb: float | None = None,
        lease_age_ms: float = 0.0,
        bounded_slack_ms: float = 0.0,
    ) -> ResidentWindowRecommendation:
        if request_count <= 0:
            raise ValueError(f"request_count must be positive, got {request_count}")

        exact_thread_rows = [
            row for row in self._rows if self._normalize_threads(row.get("num_cpu_threads")) == num_cpu_threads
        ]
        candidate_rows = exact_thread_rows if exact_thread_rows else list(self._rows)
        best_row = min(
            candidate_rows,
            key=lambda row: (
                abs(int(row["request_count"]) - request_count),
                0 if self._normalize_threads(row.get("num_cpu_threads")) == num_cpu_threads else 1,
            ),
        )

        cold_total = float(best_row["cold_then_warm_total_latency_ms"])
        preload_total = float(best_row["preloaded_warm_total_with_preload_latency_ms"])
        if cold_total <= preload_total:
            policy = "cold_then_warm"
            speedup = float(best_row["cold_then_warm_speedup_vs_nocache"])
            total_latency_ms = cold_total
        else:
            policy = "preloaded_warm"
            speedup = float(best_row["preloaded_warm_speedup_vs_nocache_including_preload"])
            total_latency_ms = preload_total
        pressure_cost_ms = max(0.0, float(queue_depth) - 1.0) * 5.0
        pressure_cost_ms += max(0.0, 1.0 - float(thermal_headroom)) * 40.0
        if memory_headroom_mb is not None:
            overflow_mb = max(0.0, float(resident_memory_mb) - float(memory_headroom_mb))
            pressure_cost_ms += overflow_mb * 0.02
        lease_margin_ms = abs(preload_total - cold_total)
        lease_horizon_requests = int(best_row["request_count"])
        reuse_horizon_requests = float(best_row["request_count"])
        if pressure_cost_ms > lease_margin_ms or lease_age_ms > max(25.0, float(request_count) * 50.0):
            lease_action = "evict"
        elif policy == "cold_then_warm":
            lease_action = "open"
        else:
            lease_action = "renew"
        return ResidentWindowRecommendation(
            request_count=int(best_row["request_count"]),
            num_cpu_threads=self._normalize_threads(best_row.get("num_cpu_threads")),
            recommended_policy=policy,
            recommended_speedup_vs_nocache=speedup,
            recommended_total_latency_ms=total_latency_ms,
            nocache_total_latency_ms=float(best_row["nocache_total_latency_ms"]),
            source_report_path=str(best_row["report_path"]),
            lease_action=lease_action,
            lease_margin_ms=lease_margin_ms,
            lease_horizon_requests=lease_horizon_requests,
            reuse_horizon_requests=reuse_horizon_requests,
        )

    @staticmethod
    def _normalize_threads(value: object) -> int | None:
        if value in (None, "", "None"):
            return None
        return int(value)
