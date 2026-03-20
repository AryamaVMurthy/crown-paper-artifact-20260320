"""Tests for sparse-controller report synthesis."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import tempfile
import unittest

from scripts.build_sparse_controller_report import build_sparse_controller_report, write_report


def _write_surface(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "scenario_id",
                "workload_id",
                "manifest_id",
                "hardware_profile_id",
                "hardware_profile_provenance",
                "latency_ms",
                "peak_memory_mb",
                "total_transfer_mb",
                "quality_score",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


class SparseControllerReportTest(unittest.TestCase):
    def test_build_report_preserves_full_winners_with_sparse_profiles(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            surface_a = root / "a.csv"
            surface_b = root / "b.csv"
            _write_surface(
                surface_a,
                [
                    {
                        "scenario_id": "nominal",
                        "workload_id": "vlm_one_shot",
                        "manifest_id": "vlm_cpu",
                        "hardware_profile_id": "measured_cpu_cache_warm",
                        "hardware_profile_provenance": "measured_device",
                        "latency_ms": 10.0,
                        "peak_memory_mb": 1.0,
                        "total_transfer_mb": 1.0,
                        "quality_score": 0.9,
                    },
                    {
                        "scenario_id": "nominal",
                        "workload_id": "vlm_one_shot",
                        "manifest_id": "vlm_cpu",
                        "hardware_profile_id": "measured_npu_htp_default",
                        "hardware_profile_provenance": "measured_device",
                        "latency_ms": 15.0,
                        "peak_memory_mb": 1.0,
                        "total_transfer_mb": 1.0,
                        "quality_score": 0.9,
                    },
                ],
            )
            _write_surface(
                surface_b,
                [
                    {
                        "scenario_id": "warm_cache",
                        "workload_id": "vlm_one_shot",
                        "manifest_id": "vlm_npu",
                        "hardware_profile_id": "measured_npu_vtcm_8mb",
                        "hardware_profile_provenance": "measured_device",
                        "latency_ms": 5.0,
                        "peak_memory_mb": 1.0,
                        "total_transfer_mb": 1.0,
                        "quality_score": 0.9,
                    },
                    {
                        "scenario_id": "warm_cache",
                        "workload_id": "vlm_one_shot",
                        "manifest_id": "vlm_npu",
                        "hardware_profile_id": "measured_npu_htp_default",
                        "hardware_profile_provenance": "measured_device",
                        "latency_ms": 8.0,
                        "peak_memory_mb": 1.0,
                        "total_transfer_mb": 1.0,
                        "quality_score": 0.9,
                    },
                ],
            )

            report = build_sparse_controller_report(
                surface_paths=(surface_a, surface_b),
                sparse_profile_ids=(
                    "measured_cpu_cache_warm",
                    "doc_modeled_cache_hot",
                    "measured_npu_vtcm_8mb",
                ),
            )

            self.assertEqual(report["summary"]["full_profile_family_count"], 3)
            self.assertEqual(report["summary"]["sparse_profile_family_count"], 3)
            self.assertEqual(report["summary"]["cell_count"], 2)
            self.assertEqual(report["summary"]["exact_winner_match_count"], 2)
            self.assertEqual(report["summary"]["exact_winner_match_rate"], 1.0)
            self.assertEqual(report["rows"][0]["winner_preserved"], True)

    def test_write_report_emits_json_markdown_and_csv(self) -> None:
        report = {
            "rows": [
                {
                    "scenario_id": "nominal",
                    "workload_id": "vlm_one_shot",
                    "full_profile_id": "measured_cpu_cache_warm",
                    "sparse_profile_id": "measured_cpu_cache_warm",
                    "full_manifest_id": "vlm_cpu",
                    "sparse_manifest_id": "vlm_cpu",
                    "full_latency_ms": 10.0,
                    "sparse_latency_ms": 10.0,
                    "latency_ratio_full_over_sparse": 1.0,
                    "winner_preserved": True,
                }
            ],
            "summary": {
                "full_profile_family_count": 21,
                "sparse_profile_family_count": 3,
                "profile_family_reduction_ratio": 7.0,
                "cell_count": 1,
                "exact_winner_match_count": 1,
                "exact_winner_match_rate": 1.0,
                "sparse_profile_ids": [
                    "measured_cpu_cache_warm",
                    "doc_modeled_cache_hot",
                    "measured_npu_vtcm_8mb",
                ],
            },
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").exists())
            self.assertTrue((out / "report.md").exists())
            self.assertTrue((out / "cells.csv").exists())
            loaded = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(loaded["summary"]["exact_winner_match_count"], 1)


if __name__ == "__main__":
    unittest.main()
