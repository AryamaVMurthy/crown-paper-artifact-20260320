import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_gemma1b_cpu_service_optimization_surface import build_surface


class Gemma1bCpuServiceOptimizationSurfaceTest(unittest.TestCase):
    def test_build_surface_selects_best_preload_inclusive_speedup(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            report_a = root / "a.json"
            report_b = root / "b.json"
            report_a.write_text(
                json.dumps(
                    {
                        "summary": {
                            "request_count": 8,
                            "num_cpu_threads": 8,
                            "nocache_total_latency_ms": 200.0,
                            "cold_then_warm_total_latency_ms": 20.0,
                            "preloaded_warm_measured_total_latency_ms": 15.0,
                            "preloaded_warm_total_with_preload_latency_ms": 18.0,
                            "cold_then_warm_speedup_vs_nocache": 10.0,
                            "preloaded_warm_speedup_vs_nocache_measured_only": 13.3333333333,
                            "preloaded_warm_speedup_vs_nocache_including_preload": 11.1111111111,
                        }
                    }
                ),
                encoding="utf-8",
            )
            report_b.write_text(
                json.dumps(
                    {
                        "summary": {
                            "request_count": 12,
                            "num_cpu_threads": 8,
                            "nocache_total_latency_ms": 240.0,
                            "cold_then_warm_total_latency_ms": 18.0,
                            "preloaded_warm_measured_total_latency_ms": 14.0,
                            "preloaded_warm_total_with_preload_latency_ms": 16.0,
                            "cold_then_warm_speedup_vs_nocache": 13.3333333333,
                            "preloaded_warm_speedup_vs_nocache_measured_only": 17.1428571428,
                            "preloaded_warm_speedup_vs_nocache_including_preload": 15.0,
                        }
                    }
                ),
                encoding="utf-8",
            )
            surface = build_surface([report_a, report_b])
        self.assertEqual(surface["row_count"], 2)
        self.assertEqual(surface["best_request_count"], 12)
        self.assertEqual(surface["best_num_cpu_threads"], 8)
        self.assertAlmostEqual(surface["best_preload_inclusive_speedup"], 15.0)


if __name__ == "__main__":
    unittest.main()
