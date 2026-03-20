import pathlib
import sys
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.run_live_device_gemma1b_cpu_preloaded_window import build_summary


class Gemma1bCpuPreloadedWindowTest(unittest.TestCase):
    def test_build_summary_reports_speedups_against_baseline(self):
        baseline_summary = {
            "request_count": 64,
            "num_cpu_threads": 8,
            "max_num_tokens": 64,
            "max_output_tokens": 4,
            "nocache_total_latency_ms": 1838891.1438389332,
            "preloaded_warm_total_with_preload_latency_ms": 114572.5911789923,
        }
        summary = build_summary(
            request_count=64,
            num_cpu_threads=8,
            max_num_tokens=24,
            max_output_tokens=4,
            preload_latency_ms=4800.0,
            measured_total_latency_ms=86400.0,
            baseline_summary=baseline_summary,
        )
        self.assertEqual(summary["status"], "pass")
        self.assertEqual(summary["max_num_tokens"], 24)
        self.assertEqual(summary["total_with_preload_latency_ms"], 91200.0)
        self.assertAlmostEqual(summary["speedup_vs_baseline_preloaded_warm"], 114572.5911789923 / 91200.0)
        self.assertAlmostEqual(summary["speedup_vs_baseline_nocache"], 1838891.1438389332 / 91200.0)


if __name__ == "__main__":
    unittest.main()
