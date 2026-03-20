import unittest

from scripts.run_live_device_fastvlm_cpu_cache_resident_service import build_service_summary


class FastvlmCpuCacheResidentServiceTest(unittest.TestCase):
    def test_build_service_summary_computes_speedups(self):
        summary = build_service_summary(
            [
                {
                    "mode": "nocache",
                    "status": "pass",
                    "request_count": 4,
                    "max_output_tokens": 16,
                    "max_visual_tokens": 96,
                    "measured_total_latency_ms": 12000.0,
                },
                {
                    "mode": "cold_then_warm",
                    "status": "pass",
                    "request_count": 4,
                    "max_output_tokens": 16,
                    "max_visual_tokens": 96,
                    "measured_total_latency_ms": 10000.0,
                },
                {
                    "mode": "preloaded_warm",
                    "status": "pass",
                    "request_count": 4,
                    "max_output_tokens": 16,
                    "max_visual_tokens": 96,
                    "measured_total_latency_ms": 9000.0,
                    "total_with_preload_latency_ms": 10500.0,
                },
            ]
        )
        self.assertAlmostEqual(summary["cold_then_warm_speedup_vs_nocache"], 1.2)
        self.assertAlmostEqual(summary["preloaded_warm_speedup_vs_nocache_measured_only"], 12000.0 / 9000.0)
        self.assertAlmostEqual(summary["preloaded_warm_speedup_vs_nocache_including_preload"], 12000.0 / 10500.0)


if __name__ == "__main__":
    unittest.main()
