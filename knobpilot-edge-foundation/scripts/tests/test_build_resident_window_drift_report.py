import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_resident_window_drift_report import build_report, write_report


class ResidentWindowDriftReportTest(unittest.TestCase):
    def test_build_report_summarizes_early_late_drift(self):
        surfaces = {
            32: {
                "modes": [
                    {"mode": "nocache", "runs": [{"latency_ms": 100.0, "status": "pass"}, {"latency_ms": 102.0, "status": "pass"}, {"latency_ms": 101.0, "status": "pass"}, {"latency_ms": 103.0, "status": "pass"}]},
                    {"mode": "cold_then_warm", "runs": [{"latency_ms": 300.0, "status": "pass"}, {"latency_ms": 50.0, "status": "pass"}, {"latency_ms": 49.0, "status": "pass"}, {"latency_ms": 50.0, "status": "pass"}]},
                    {"mode": "preloaded_warm", "runs": [{"latency_ms": 52.0, "status": "pass"}, {"latency_ms": 51.0, "status": "pass"}, {"latency_ms": 50.0, "status": "pass"}, {"latency_ms": 51.0, "status": "pass"}]},
                ]
            }
        }

        report = build_report(surfaces=surfaces)

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["row_count"], 3)
        cold = next(row for row in report["rows"] if row["mode"] == "cold_then_warm")
        self.assertAlmostEqual(cold["late_vs_early_ratio"], 50.0 / 300.0)
        self.assertAlmostEqual(cold["steady_late_vs_steady_early_ratio"], 50.0 / 50.0)
        preloaded = next(row for row in report["rows"] if row["mode"] == "preloaded_warm")
        self.assertAlmostEqual(preloaded["late_vs_early_ratio"], 51.0 / 52.0)
        self.assertIn("warm_steady_state_flat", report["summary"])

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "request_count": 64,
                    "mode": "preloaded_warm",
                    "early_mean_ms": 1711.9,
                    "late_mean_ms": 1706.0,
                    "late_vs_early_ratio": 0.9965,
                    "steady_early_mean_ms": 1711.9,
                    "steady_late_mean_ms": 1706.0,
                    "steady_late_vs_steady_early_ratio": 0.9965,
                    "first_request_ms": 1751.2,
                    "last_request_ms": 1676.4,
                    "interpretation": "steady-state drift is negligible",
                }
            ],
            "summary": {"warm_steady_state_flat": True},
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "report.md").is_file())
            self.assertTrue((out / "rows.csv").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["row_count"], 1)


if __name__ == "__main__":
    unittest.main()
