import unittest

from scripts.run_live_device_gemma270_cpu_cache_resident_service import build_service_summary


class Gemma270CpuCacheResidentServiceTest(unittest.TestCase):
    def test_build_service_summary_computes_speedups(self):
        summary = build_service_summary(
            [
                {
                    "mode": "nocache",
                    "status": "pass",
                    "request_count": 4,
                    "num_cpu_threads": 8,
                    "max_num_tokens": 32,
                    "max_output_tokens": 4,
                    "measured_total_latency_ms": 4000.0,
                },
                {
                    "mode": "cold_then_warm",
                    "status": "pass",
                    "request_count": 4,
                    "num_cpu_threads": 8,
                    "max_num_tokens": 32,
                    "max_output_tokens": 4,
                    "measured_total_latency_ms": 2000.0,
                },
                {
                    "mode": "preloaded_warm",
                    "status": "pass",
                    "request_count": 4,
                    "num_cpu_threads": 8,
                    "max_num_tokens": 32,
                    "max_output_tokens": 4,
                    "measured_total_latency_ms": 1800.0,
                    "total_with_preload_latency_ms": 2200.0,
                },
            ]
        )
        self.assertAlmostEqual(summary["cold_then_warm_speedup_vs_nocache"], 2.0)
        self.assertAlmostEqual(summary["preloaded_warm_speedup_vs_nocache_measured_only"], 4000.0 / 1800.0)
        self.assertAlmostEqual(summary["preloaded_warm_speedup_vs_nocache_including_preload"], 4000.0 / 2200.0)


if __name__ == "__main__":
    unittest.main()
