#!/usr/bin/env python3
"""Build a sparse first-order controller report from retained profile sweeps."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Iterable


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SPARSE_PROFILE_IDS = (
    "measured_cpu_cache_warm",
    "doc_modeled_cache_hot",
    "measured_npu_vtcm_8mb",
)


def _iter_surface_rows(surface_paths: Iterable[Path]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for surface_path in surface_paths:
        with surface_path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows.extend(reader)
    return rows


def build_sparse_controller_report(
    *,
    surface_paths: tuple[Path, ...],
    sparse_profile_ids: tuple[str, ...] = DEFAULT_SPARSE_PROFILE_IDS,
) -> dict[str, object]:
    rows = _iter_surface_rows(surface_paths)
    if not rows:
        raise ValueError("No surface rows were loaded")

    full_profiles = sorted({str(row["hardware_profile_id"]) for row in rows})
    sparse_profiles = tuple(sorted(dict.fromkeys(sparse_profile_ids)))

    per_cell: dict[tuple[str, str], dict[str, tuple[float, str, str] | None]] = {}
    for row in rows:
        key = (str(row["scenario_id"]), str(row["workload_id"]))
        latency_ms = float(row["latency_ms"])
        profile_id = str(row["hardware_profile_id"])
        manifest_id = str(row["manifest_id"])
        cell = per_cell.setdefault(key, {"full": None, "sparse": None})
        if cell["full"] is None or latency_ms < cell["full"][0]:
            cell["full"] = (latency_ms, profile_id, manifest_id)
        if profile_id in sparse_profiles:
            if cell["sparse"] is None or latency_ms < cell["sparse"][0]:
                cell["sparse"] = (latency_ms, profile_id, manifest_id)

    output_rows: list[dict[str, object]] = []
    exact_match_count = 0
    for (scenario_id, workload_id), cell in sorted(per_cell.items()):
        full = cell["full"]
        sparse = cell["sparse"]
        if full is None or sparse is None:
            raise ValueError(
                f"Missing full/sparse best row for scenario={scenario_id!r}, workload={workload_id!r}"
            )
        winner_preserved = full[1] == sparse[1] and full[2] == sparse[2]
        if winner_preserved:
            exact_match_count += 1
        output_rows.append(
            {
                "scenario_id": scenario_id,
                "workload_id": workload_id,
                "full_profile_id": full[1],
                "sparse_profile_id": sparse[1],
                "full_manifest_id": full[2],
                "sparse_manifest_id": sparse[2],
                "full_latency_ms": round(full[0], 6),
                "sparse_latency_ms": round(sparse[0], 6),
                "latency_ratio_full_over_sparse": round(full[0] / sparse[0], 6),
                "winner_preserved": winner_preserved,
            }
        )

    cell_count = len(output_rows)
    return {
        "rows": output_rows,
        "summary": {
            "full_profile_family_count": len(full_profiles),
            "sparse_profile_family_count": len(sparse_profiles),
            "profile_family_reduction_ratio": round(
                len(full_profiles) / len(sparse_profiles), 6
            ),
            "cell_count": cell_count,
            "exact_winner_match_count": exact_match_count,
            "exact_winner_match_rate": round(exact_match_count / cell_count, 6),
            "sparse_profile_ids": list(sparse_profiles),
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    rows = report["rows"]
    fieldnames = list(rows[0].keys()) if rows else []
    with (output_dir / "cells.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    summary = report["summary"]
    lines = [
        "# Sparse Controller Report",
        "",
        f"- full profile family count: `{summary['full_profile_family_count']}`",
        f"- sparse profile family count: `{summary['sparse_profile_family_count']}`",
        f"- reduction ratio: `{summary['profile_family_reduction_ratio']}`",
        f"- cell count: `{summary['cell_count']}`",
        f"- exact winner match count: `{summary['exact_winner_match_count']}`",
        f"- exact winner match rate: `{summary['exact_winner_match_rate']}`",
        f"- sparse profile ids: `{summary['sparse_profile_ids']}`",
        "",
        "| scenario_id | workload_id | full_profile_id | sparse_profile_id | full_manifest_id | sparse_manifest_id | full_latency_ms | sparse_latency_ms | latency_ratio_full_over_sparse | winner_preserved |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['scenario_id']} | {row['workload_id']} | {row['full_profile_id']} | "
            f"{row['sparse_profile_id']} | {row['full_manifest_id']} | {row['sparse_manifest_id']} | "
            f"{row['full_latency_ms']} | {row['sparse_latency_ms']} | "
            f"{row['latency_ratio_full_over_sparse']} | {row['winner_preserved']} |"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    report = build_sparse_controller_report(
        surface_paths=(
            REPO_ROOT
            / "docs"
            / "reports"
            / "knobpilot_hardware_profile_sweep_measured_cache_20260316"
            / "surface.csv",
            REPO_ROOT
            / "docs"
            / "reports"
            / "knobpilot_hardware_profile_sweep_measured_vtcm_20260316"
            / "surface.csv",
            REPO_ROOT
            / "docs"
            / "reports"
            / "knobpilot_hardware_profile_sweep_measured_htp_20260316"
            / "surface.csv",
        )
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
