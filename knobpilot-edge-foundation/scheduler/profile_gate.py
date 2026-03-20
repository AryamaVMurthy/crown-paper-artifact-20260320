"""Sparse profile-family gate loaded from retained measured evidence."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


DEFAULT_SPARSE_CONTROLLER_REPORT = Path("docs/reports/sparse_controller_20260318/report.json")
DEFAULT_BACKEND_WIN_REGION_REPORT = Path("docs/reports/backend_win_region_20260318/report.json")
DEFAULT_NPU_COMBO_PATTERN = "*_npu_htp_vtcm_combo_sweep_*/report.json"


@dataclass(frozen=True)
class SparseControllerBank:
    sparse_profile_ids: tuple[str, ...]
    full_profile_family_count: int
    sparse_profile_family_count: int
    profile_family_reduction_ratio: float
    exact_winner_match_rate: float


@dataclass(frozen=True)
class PhaseOwnershipBank:
    row_count: int
    winner_backend_family_by_workload_state: dict[tuple[str, str], str]
    winner_manifest_id_by_workload_state: dict[tuple[str, str], str]
    ownership_class_by_workload_state: dict[tuple[str, str], str]
    headline_speedup_by_workload_state: dict[tuple[str, str], float]


@dataclass(frozen=True)
class NPUComboBank:
    row_count_by_stage: dict[str, int]
    best_combo_by_stage: dict[str, tuple[str, int]]
    baseline_combo_by_stage: dict[str, tuple[str, int]]
    best_speedup_by_stage: dict[str, float]
    report_path_by_stage: dict[str, str]


def load_sparse_controller_bank(*, repo_root: Path, report_path: Path | None = None) -> SparseControllerBank:
    report_path = report_path or (repo_root / DEFAULT_SPARSE_CONTROLLER_REPORT)
    if not report_path.is_file():
        raise FileNotFoundError(f"Missing sparse-controller report: {report_path}")

    payload = json.loads(report_path.read_text(encoding="utf-8"))
    summary = payload.get("summary")
    if not isinstance(summary, dict):
        raise ValueError(f"Malformed sparse-controller report summary: {report_path}")

    sparse_profile_ids = summary.get("sparse_profile_ids")
    if not isinstance(sparse_profile_ids, list) or not sparse_profile_ids:
        raise ValueError(f"Missing sparse profile ids in sparse-controller report: {report_path}")

    try:
        full_profile_family_count = int(summary["full_profile_family_count"])
        sparse_profile_family_count = int(summary["sparse_profile_family_count"])
        profile_family_reduction_ratio = float(summary["profile_family_reduction_ratio"])
        exact_winner_match_rate = float(summary["exact_winner_match_rate"])
    except KeyError as exc:
        raise ValueError(f"Malformed sparse-controller report summary: {report_path}") from exc

    return SparseControllerBank(
        sparse_profile_ids=tuple(str(profile_id) for profile_id in sparse_profile_ids),
        full_profile_family_count=full_profile_family_count,
        sparse_profile_family_count=sparse_profile_family_count,
        profile_family_reduction_ratio=profile_family_reduction_ratio,
        exact_winner_match_rate=exact_winner_match_rate,
    )


def load_phase_ownership_bank(*, repo_root: Path, report_path: Path | None = None) -> PhaseOwnershipBank:
    report_path = report_path or (repo_root / DEFAULT_BACKEND_WIN_REGION_REPORT)
    if not report_path.is_file():
        raise FileNotFoundError(f"Missing phase-ownership report: {report_path}")

    payload = json.loads(report_path.read_text(encoding="utf-8"))
    if payload.get("status") != "pass":
        raise ValueError(f"Malformed phase-ownership report status: {report_path}")

    rows = payload.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Malformed phase-ownership report rows: {report_path}")

    winner_backend_family_by_workload_state: dict[tuple[str, str], str] = {}
    winner_manifest_id_by_workload_state: dict[tuple[str, str], str] = {}
    ownership_class_by_workload_state: dict[tuple[str, str], str] = {}
    headline_speedup_by_workload_state: dict[tuple[str, str], float] = {}

    for row in rows:
        if not isinstance(row, dict):
            raise ValueError(f"Malformed phase-ownership row in report: {report_path}")
        workload_id = row.get("workload_id")
        state_regime = row.get("state_regime")
        winner_backend_family = row.get("winner_backend_family")
        winner_manifest_id = row.get("winner_manifest_id")
        ownership_class = row.get("ownership_class")
        headline_speedup = row.get("headline_speedup")
        if not all(
            isinstance(value, str) and value
            for value in (workload_id, state_regime, winner_backend_family, winner_manifest_id, ownership_class)
        ):
            raise ValueError(f"Malformed phase-ownership row in report: {report_path}")
        if not isinstance(headline_speedup, (int, float)) or float(headline_speedup) <= 0.0:
            raise ValueError(f"Malformed phase-ownership speedup in report: {report_path}")
        key = (str(workload_id), str(state_regime))
        winner_backend_family_by_workload_state[key] = str(winner_backend_family)
        winner_manifest_id_by_workload_state[key] = str(winner_manifest_id)
        ownership_class_by_workload_state[key] = str(ownership_class)
        headline_speedup_by_workload_state[key] = float(headline_speedup)

    return PhaseOwnershipBank(
        row_count=len(rows),
        winner_backend_family_by_workload_state=winner_backend_family_by_workload_state,
        winner_manifest_id_by_workload_state=winner_manifest_id_by_workload_state,
        ownership_class_by_workload_state=ownership_class_by_workload_state,
        headline_speedup_by_workload_state=headline_speedup_by_workload_state,
    )


def _stage_id_from_report_dir(report_dir_name: str) -> str:
    parts = report_dir_name.split("_")
    if len(parts) < 4:
        raise ValueError(f"Cannot infer stage id from report dir {report_dir_name!r}")
    return f"{parts[0]}.{parts[1]}"


def load_npu_combo_bank(*, repo_root: Path, pattern: str = DEFAULT_NPU_COMBO_PATTERN) -> NPUComboBank:
    reports_root = repo_root / "docs" / "reports"
    if not reports_root.is_dir():
        raise FileNotFoundError(f"Missing reports root for NPU combo bank loading: {reports_root}")

    report_paths = sorted(reports_root.glob(pattern))
    if not report_paths:
        raise FileNotFoundError(f"Missing NPU combo sweep reports under: {reports_root}")

    row_count_by_stage: dict[str, int] = {}
    best_combo_by_stage: dict[str, tuple[str, int]] = {}
    baseline_combo_by_stage: dict[str, tuple[str, int]] = {}
    best_speedup_by_stage: dict[str, float] = {}
    report_path_by_stage: dict[str, str] = {}

    for report_path in report_paths:
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        summary = payload.get("summary")
        rows = payload.get("rows")
        if not isinstance(summary, dict) or not isinstance(rows, list) or not rows:
            raise ValueError(f"Malformed NPU combo report: {report_path}")
        stage_id = _stage_id_from_report_dir(report_path.parent.name)
        try:
            best_mode = str(summary["best_mode"])
            best_vtcm_size_mb = int(summary["best_vtcm_size_mb"])
            baseline_mode = str(summary["baseline_mode"])
            baseline_vtcm_size_mb = int(summary["baseline_vtcm_size_mb"])
            best_speedup = float(summary["best_speedup_vs_baseline"])
            row_count = int(summary["row_count"])
        except KeyError as exc:
            raise ValueError(f"Malformed NPU combo report summary: {report_path}") from exc
        if row_count <= 0 or best_speedup <= 0.0:
            raise ValueError(f"Malformed NPU combo report summary values: {report_path}")
        row_count_by_stage[stage_id] = row_count
        best_combo_by_stage[stage_id] = (best_mode, best_vtcm_size_mb)
        baseline_combo_by_stage[stage_id] = (baseline_mode, baseline_vtcm_size_mb)
        best_speedup_by_stage[stage_id] = best_speedup
        report_path_by_stage[stage_id] = str(report_path.relative_to(repo_root))

    return NPUComboBank(
        row_count_by_stage=row_count_by_stage,
        best_combo_by_stage=best_combo_by_stage,
        baseline_combo_by_stage=baseline_combo_by_stage,
        best_speedup_by_stage=best_speedup_by_stage,
        report_path_by_stage=report_path_by_stage,
    )
