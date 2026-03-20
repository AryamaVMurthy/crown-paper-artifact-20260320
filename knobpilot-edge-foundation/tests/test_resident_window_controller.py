import json
import importlib.util
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "scheduler" / "resident_window_controller.py"
    spec = importlib.util.spec_from_file_location("resident_window_controller", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class ResidentWindowControllerTest(unittest.TestCase):
    def test_recommend_prefers_exact_thread_row_and_best_policy(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            surface_path = pathlib.Path(tmpdir) / "surface.json"
            surface_path.write_text(
                json.dumps(
                    {
                        "rows": [
                            {
                                "request_count": 4,
                                "num_cpu_threads": None,
                                "nocache_total_latency_ms": 1000.0,
                                "cold_then_warm_total_latency_ms": 100.0,
                                "preloaded_warm_total_with_preload_latency_ms": 120.0,
                                "cold_then_warm_speedup_vs_nocache": 10.0,
                                "preloaded_warm_speedup_vs_nocache_including_preload": 8.333333,
                                "report_path": "docs/reports/req4.json",
                            },
                            {
                                "request_count": 64,
                                "num_cpu_threads": 8,
                                "nocache_total_latency_ms": 2000.0,
                                "cold_then_warm_total_latency_ms": 125.0,
                                "preloaded_warm_total_with_preload_latency_ms": 124.0,
                                "cold_then_warm_speedup_vs_nocache": 16.0,
                                "preloaded_warm_speedup_vs_nocache_including_preload": 16.129032,
                                "report_path": "docs/reports/req64.json",
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )
            controller = module.ResidentWindowController.from_surface_path(surface_path)

            rec = controller.recommend(request_count=60, num_cpu_threads=8)

        self.assertEqual(rec.request_count, 64)
        self.assertEqual(rec.num_cpu_threads, 8)
        self.assertEqual(rec.recommended_policy, "preloaded_warm")
        self.assertAlmostEqual(rec.recommended_speedup_vs_nocache, 16.129032)
        self.assertEqual(rec.source_report_path, "docs/reports/req64.json")

    def test_recommend_reports_lease_metadata_for_open_policy(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            surface_path = pathlib.Path(tmpdir) / "surface.json"
            surface_path.write_text(
                json.dumps(
                    {
                        "rows": [
                            {
                                "request_count": 4,
                                "num_cpu_threads": None,
                                "nocache_total_latency_ms": 1000.0,
                                "cold_then_warm_total_latency_ms": 100.0,
                                "preloaded_warm_total_with_preload_latency_ms": 120.0,
                                "cold_then_warm_speedup_vs_nocache": 10.0,
                                "preloaded_warm_speedup_vs_nocache_including_preload": 8.333333,
                                "report_path": "docs/reports/req4.json",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            controller = module.ResidentWindowController.from_surface_path(surface_path)

            rec = controller.recommend(
                request_count=4,
                num_cpu_threads=None,
                queue_depth=1,
                thermal_headroom=1.0,
                resident_memory_mb=0.0,
                memory_headroom_mb=2048.0,
                bounded_slack_ms=50.0,
                lease_age_ms=5.0,
            )

        self.assertEqual(rec.recommended_policy, "cold_then_warm")
        self.assertEqual(rec.lease_action, "open")
        self.assertEqual(rec.lease_horizon_requests, 4)
        self.assertGreater(rec.lease_margin_ms, 0.0)
        self.assertGreater(rec.reuse_horizon_requests, 0.0)

    def test_recommend_falls_back_to_nearest_row_when_thread_missing(self):
        module = load_module()
        controller = module.ResidentWindowController(
            rows=(
                {
                    "request_count": 8,
                    "num_cpu_threads": 8,
                    "nocache_total_latency_ms": 1000.0,
                    "cold_then_warm_total_latency_ms": 80.0,
                    "preloaded_warm_total_with_preload_latency_ms": 90.0,
                    "cold_then_warm_speedup_vs_nocache": 12.5,
                    "preloaded_warm_speedup_vs_nocache_including_preload": 11.111111,
                    "report_path": "docs/reports/req8.json",
                },
            )
        )

        rec = controller.recommend(request_count=9, num_cpu_threads=None)

        self.assertEqual(rec.request_count, 8)
        self.assertEqual(rec.recommended_policy, "cold_then_warm")


if __name__ == "__main__":
    unittest.main()
