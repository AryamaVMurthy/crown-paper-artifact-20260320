import pathlib
import sys
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.run_live_device_gemma1b_cpu_cache_resident_service import build_service_summary


class Gemma1bCpuCacheResidentServiceTest(unittest.TestCase):
    def test_build_service_summary_reports_speedups(self):
        modes = [
            {
                "mode": "nocache",
                "status": "pass",
                "request_count": 4,
                "max_num_tokens": 24,
                "max_output_tokens": 4,
                "measured_total_latency_ms": 40000.0,
                "total_with_preload_latency_ms": 40000.0,
            },
            {
                "mode": "cold_then_warm",
                "status": "pass",
                "request_count": 4,
                "max_num_tokens": 24,
                "max_output_tokens": 4,
                "measured_total_latency_ms": 10000.0,
                "total_with_preload_latency_ms": 10000.0,
            },
            {
                "mode": "preloaded_warm",
                "status": "pass",
                "request_count": 4,
                "max_num_tokens": 24,
                "max_output_tokens": 4,
                "measured_total_latency_ms": 8000.0,
                "total_with_preload_latency_ms": 10000.0,
            },
        ]
        summary = build_service_summary(modes)
        self.assertEqual(summary["status"], "pass")
        self.assertEqual(summary["request_count"], 4)
        self.assertEqual(summary["max_num_tokens"], 24)
        self.assertEqual(summary["max_output_tokens"], 4)
        self.assertAlmostEqual(summary["cold_then_warm_speedup_vs_nocache"], 4.0)
        self.assertAlmostEqual(summary["preloaded_warm_speedup_vs_nocache_measured_only"], 5.0)
        self.assertAlmostEqual(summary["preloaded_warm_speedup_vs_nocache_including_preload"], 4.0)


if __name__ == "__main__":
    unittest.main()
