import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_resident_window_ablation_report import build_report, write_report


class ResidentWindowAblationReportTest(unittest.TestCase):
    def test_build_report_recommends_lazy_window_when_preload_is_worse(self):
        surface = {
            "rows": [
                {
                    "request_count": 4,
                    "num_cpu_threads": None,
                    "nocache_total_latency_ms": 114543.8847829646,
                    "cold_then_warm_total_latency_ms": 10416.249828005675,
                    "preloaded_warm_total_with_preload_latency_ms": 12053.152345004492,
                    "cold_then_warm_speedup_vs_nocache": 10.996652986854818,
                    "preloaded_warm_speedup_vs_nocache_including_preload": 9.503230483138966,
                },
                {
                    "request_count": 64,
                    "num_cpu_threads": 8,
                    "nocache_total_latency_ms": 1838891.1438389332,
                    "cold_then_warm_total_latency_ms": 113317.07118704799,
                    "preloaded_warm_total_with_preload_latency_ms": 114572.95543099808,
                    "cold_then_warm_speedup_vs_nocache": 16.227838617568473,
                    "preloaded_warm_speedup_vs_nocache_including_preload": 16.050009211767804,
                },
            ]
        }

        report = build_report(surface=surface)

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["row_count"], 2)
        first = report["rows"][0]
        self.assertEqual(first["recommended_policy"], "cold_then_warm")
        self.assertIn("serialized preload", first["recommendation_note"])
        self.assertAlmostEqual(first["recommended_speedup_vs_nocache"], 10.996652986854818)
        self.assertEqual(report["summary"]["dominant_policy"], "cold_then_warm")
        self.assertEqual(report["summary"]["all_rows_agree"], True)

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "request_count": 8,
                    "num_cpu_threads": 8,
                    "nocache_total_latency_ms": 200.0,
                    "cold_then_warm_total_latency_ms": 20.0,
                    "preloaded_warm_total_with_preload_latency_ms": 25.0,
                    "recommended_policy": "cold_then_warm",
                    "recommended_total_latency_ms": 20.0,
                    "recommended_speedup_vs_nocache": 10.0,
                    "recommendation_note": "lazy open beats serialized preload",
                }
            ],
            "summary": {"dominant_policy": "cold_then_warm", "all_rows_agree": True},
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "report.md").is_file())
            self.assertTrue((out / "rows.csv").is_file())


if __name__ == "__main__":
    unittest.main()
