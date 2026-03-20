"""Measured cache-opportunity profiling for the retained scheduler artifact."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


@dataclass(frozen=True)
class StageOpportunity:
    category: str
    stage_id: str
    best_speedup: float
    report_path: str
    metadata: dict[str, object]


@dataclass(frozen=True)
class ServiceWindowOpportunity:
    stage_id: str
    best_request_count: int
    best_num_cpu_threads: int | None
    best_speedup_vs_nocache: float
    report_path: str


@dataclass(frozen=True)
class CacheOpportunityProfile:
    stage_opportunities: tuple[StageOpportunity, ...]
    service_window_opportunities: tuple[ServiceWindowOpportunity, ...]

    def best_service_window_for_stage(self, stage_id: str) -> ServiceWindowOpportunity | None:
        matches = [row for row in self.service_window_opportunities if row.stage_id == stage_id]
        if not matches:
            return None
        return max(matches, key=lambda row: row.best_speedup_vs_nocache)


def load_cache_opportunity_profile(*, repo_root: Path) -> CacheOpportunityProfile:
    reports_root = repo_root / "docs" / "reports"
    if not reports_root.is_dir():
        raise FileNotFoundError(f"Missing reports root: {reports_root}")

    stage_rows: list[StageOpportunity] = []
    stage_rows.append(
        _load_stage_summary(
            category="cpu_cache",
            stage_id="gemma1b.cpu",
            report_path=reports_root / "gemma1b_cpu_cache_sweep_20260317" / "report.json",
            best_key="best_speedup_vs_baseline",
            metadata_keys=("best_cache_state", "best_latency_ms"),
        )
    )
    stage_rows.append(
        _load_stage_summary(
            category="cpu_threads",
            stage_id="gemma1b.cpu",
            report_path=reports_root / "gemma1b_cpu_thread_sweep_20260317" / "report.json",
            best_key="best_speedup_vs_baseline",
            metadata_keys=("best_thread_count", "best_latency_ms"),
        )
    )
    stage_rows.append(
        _load_stage_summary(
            category="npu_vtcm",
            stage_id="gemma1b.npu",
            report_path=reports_root / "gemma1b_npu_vtcm_sweep_20260317" / "report.json",
            best_key="best_speedup_vs_baseline",
            metadata_keys=("best_vtcm_size_mb", "best_latency_ms"),
        )
    )
    stage_rows.append(
        _load_stage_summary(
            category="cpu_cache",
            stage_id="gemma270.cpu",
            report_path=reports_root / "gemma270_cpu_cache_sweep_20260316" / "report.json",
            best_key="best_speedup_vs_baseline",
            metadata_keys=("best_cache_state", "best_latency_ms"),
        )
    )
    stage_rows.append(
        _load_stage_summary(
            category="cpu_threads",
            stage_id="gemma270.cpu",
            report_path=reports_root / "gemma270_cpu_thread_sweep_20260316" / "report.json",
            best_key="best_speedup_vs_baseline",
            metadata_keys=("best_thread_count", "best_latency_ms"),
        )
    )
    stage_rows.append(
        _load_stage_summary(
            category="cpu_cache",
            stage_id="fastvlm.cpu",
            report_path=reports_root / "fastvlm_cpu_cache_sweep_20260317" / "report.json",
            best_key="best_speedup_vs_baseline",
            metadata_keys=("best_cache_state", "best_latency_ms"),
        )
    )
    service_rows = _load_service_window_rows(
        reports_root / "gemma1b_cpu_service_optimization_surface_20260317" / "surface.json"
    )
    optional_service_reports = (
        (
            "gemma270.cpu",
            reports_root / "gemma270_cpu_cache_resident_service_req8_20260318" / "report.json",
        ),
        (
            "gemma270.cpu",
            reports_root / "gemma270_cpu_cache_resident_service_req16_t8_20260318" / "report.json",
        ),
        (
            "gemma270.cpu",
            reports_root / "gemma270_cpu_cache_resident_service_req16_t1_20260318" / "report.json",
        ),
        (
            "fastvlm.cpu",
            reports_root / "fastvlm_cpu_cache_resident_service_req4_20260318" / "report.json",
        ),
        (
            "fastvlm.cpu",
            reports_root / "fastvlm_cpu_cache_resident_service_req8_20260318" / "report.json",
        ),
    )
    for stage_id, report_path in optional_service_reports:
        if report_path.is_file():
            service_rows.append(_load_service_window_summary(stage_id=stage_id, report_path=report_path))
    return CacheOpportunityProfile(
        stage_opportunities=tuple(stage_rows),
        service_window_opportunities=tuple(service_rows),
    )


def _load_stage_summary(
    *,
    category: str,
    stage_id: str,
    report_path: Path,
    best_key: str,
    metadata_keys: tuple[str, ...],
) -> StageOpportunity:
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    summary = payload.get("summary")
    if not isinstance(summary, dict):
        raise ValueError(f"{report_path}: summary must be an object")
    if summary.get("status") != "pass":
        raise ValueError(f"{report_path}: summary status must be pass")
    metadata = {key: summary[key] for key in metadata_keys if key in summary}
    return StageOpportunity(
        category=category,
        stage_id=stage_id,
        best_speedup=float(summary[best_key]),
        report_path=str(report_path.relative_to(report_path.parents[2])),
        metadata=metadata,
    )


def _load_service_window_rows(surface_path: Path) -> list[ServiceWindowOpportunity]:
    payload = json.loads(surface_path.read_text(encoding="utf-8"))
    rows = payload.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{surface_path}: rows must be a non-empty list")
    normalized: list[ServiceWindowOpportunity] = []
    for row in rows:
        normalized.append(
            ServiceWindowOpportunity(
                stage_id="gemma1b.cpu",
                best_request_count=int(row["request_count"]),
                best_num_cpu_threads=_normalize_threads(row.get("num_cpu_threads")),
                best_speedup_vs_nocache=max(
                    float(row["cold_then_warm_speedup_vs_nocache"]),
                    float(row["preloaded_warm_speedup_vs_nocache_including_preload"]),
                ),
                report_path=str(row["report_path"]),
            )
        )
    return normalized


def _load_service_window_summary(*, stage_id: str, report_path: Path) -> ServiceWindowOpportunity:
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    summary = payload.get("summary")
    if not isinstance(summary, dict):
        raise ValueError(f"{report_path}: summary must be an object")
    if summary.get("status") != "pass":
        raise ValueError(f"{report_path}: summary status must be pass")
    return ServiceWindowOpportunity(
        stage_id=stage_id,
        best_request_count=int(summary["request_count"]),
        best_num_cpu_threads=_normalize_threads(summary.get("num_cpu_threads")),
        best_speedup_vs_nocache=max(
            float(summary["cold_then_warm_speedup_vs_nocache"]),
            float(summary["preloaded_warm_speedup_vs_nocache_including_preload"]),
        ),
        report_path=str(report_path.relative_to(report_path.parents[2])),
    )


def _normalize_threads(value: object) -> int | None:
    if value in (None, "", "None"):
        return None
    return int(value)
