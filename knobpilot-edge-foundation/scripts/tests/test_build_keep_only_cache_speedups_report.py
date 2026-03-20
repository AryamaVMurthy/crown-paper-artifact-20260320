import json
import pathlib
import tempfile
import unittest

from scripts.build_keep_only_cache_speedups_report import (
    build_keep_only_cache_speedups_report,
)


class BuildKeepOnlyCacheSpeedupsReportTest(unittest.TestCase):
    def test_keeps_only_significant_speedups(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            resident = root / "resident.json"
            resident.write_text(
                json.dumps(
                    {
                        "summary": {
                            "cold_then_warm_speedup_vs_nocache": {"mean": 11.0},
                            "preloaded_warm_speedup_vs_nocache_including_preload": {"mean": 9.5},
                        }
                    }
                ),
                encoding="utf-8",
            )
            surface = root / "surface.json"
            surface.write_text(
                json.dumps(
                    {
                        "best_preload_inclusive_speedup": 16.0,
                        "best_request_count": 64,
                        "best_num_cpu_threads": 8,
                    }
                ),
                encoding="utf-8",
            )
            inventory = root / "inventory.json"
            inventory.write_text(
                json.dumps(
                    {
                        "summary": [
                            {
                                "category": "cpu_threads",
                                "best_speedup_vs_baseline": 3.7,
                                "best_latency_ms": 1700.0,
                                "report_path": "docs/reports/thread.json",
                            },
                            {
                                "category": "npu_cache",
                                "best_speedup_vs_baseline": 1.04,
                                "best_latency_ms": 62.0,
                                "report_path": "docs/reports/npu_cache.json",
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )

            report = build_keep_only_cache_speedups_report(
                resident_holdout_path=resident,
                service_surface_path=surface,
                knob_inventory_path=inventory,
                promotion_threshold=1.10,
            )

        signal_ids = [row["signal_id"] for row in report["rows"]]
        self.assertEqual(
            signal_ids,
            [
                "gemma1b_cpu_best_preload_window_vs_nocache",
                "gemma1b_cpu_cold_then_warm_vs_nocache",
                "gemma1b_cpu_preloaded_warm_vs_nocache_including_preload",
                "cpu_threads_best_point",
            ],
        )
        self.assertEqual(report["summary"]["kept_count"], 4)
        self.assertEqual(report["summary"]["top_signal_id"], "gemma1b_cpu_best_preload_window_vs_nocache")


if __name__ == "__main__":
    unittest.main()
