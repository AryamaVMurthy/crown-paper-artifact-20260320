"""Tests for support-drift synthesis from cache sweep reports."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from scripts.build_support_drift_report import build_support_drift_report, write_report


def _write_report(path: Path, *, cold_status: str, warm_status: str, cold_build: bool, warm_load: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "summary": {
                    "status": "pass" if cold_status == "pass" and warm_status == "pass" else "fail",
                    "best_cache_state": "warm_cache",
                    "best_speedup_vs_baseline": 2.0,
                    "warm_vs_cold_speedup": 1.5,
                },
                "rows": [
                    {
                        "cache_state": "nocache",
                        "status": "pass",
                        "metadata": {"cache": {"cache_dir": ":nocache", "cache_build_detected": False, "cache_load_detected": False}},
                    },
                    {
                        "cache_state": "cold_cache",
                        "status": cold_status,
                        "metadata": {"cache": {"cache_dir": "/tmp/cache", "cache_build_detected": cold_build, "cache_load_detected": False}},
                    },
                    {
                        "cache_state": "warm_cache",
                        "status": warm_status,
                        "metadata": {"cache": {"cache_dir": "/tmp/cache", "cache_build_detected": False, "cache_load_detected": warm_load}},
                    },
                ],
            }
        ),
        encoding="utf-8",
    )


class SupportDriftReportTest(unittest.TestCase):
    def test_build_report_detects_accepted_but_opaque_lane(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            supported = root / "gemma1b_cpu_cache_sweep_20260317" / "report.json"
            opaque = root / "fastvlm_npu_cache_sweep_20260317" / "report.json"
            _write_report(supported, cold_status="pass", warm_status="pass", cold_build=True, warm_load=True)
            _write_report(opaque, cold_status="fail", warm_status="fail", cold_build=False, warm_load=False)

            report = build_support_drift_report((supported, opaque))
            rows = {row["lane_id"]: row for row in report["rows"]}
            self.assertEqual(rows["gemma1b_cpu"]["classification"], "observable_cache_supported")
            self.assertEqual(rows["fastvlm_npu"]["classification"], "accepted_but_opaque")
            self.assertTrue(report["summary"]["silent_invalid_config_detected"])
            self.assertEqual(report["summary"]["headline_case"], "fastvlm_npu")

    def test_write_report_emits_files(self) -> None:
        report = {
            "summary": {
                "lane_count": 2,
                "observable_cache_supported_count": 1,
                "accepted_but_opaque_count": 1,
                "explicit_failure_count": 0,
                "silent_invalid_config_detected": True,
                "headline_case": "fastvlm_npu",
            },
            "rows": [
                {
                    "lane_id": "fastvlm_npu",
                    "report_path": "docs/reports/fastvlm_npu_cache_sweep_20260317/report.json",
                    "summary_status": "fail",
                    "best_cache_state": "cold_cache",
                    "best_speedup_vs_baseline": 1.0,
                    "warm_vs_cold_speedup": 1.0,
                    "classification": "accepted_but_opaque",
                    "interpretation": "runtime accepted cache_dir but emitted neither cache-build nor cache-load markers",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").exists())
            self.assertTrue((out / "report.md").exists())
            self.assertTrue((out / "rows.csv").exists())


if __name__ == "__main__":
    unittest.main()
