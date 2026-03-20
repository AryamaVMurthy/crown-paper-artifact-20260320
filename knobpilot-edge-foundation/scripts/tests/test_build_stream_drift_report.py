import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_stream_drift_report import build_report, write_report


class StreamDriftReportTest(unittest.TestCase):
    def test_build_report_summarizes_base_refresh_and_holdout(self):
        report = build_report(
            base_stream_report={
                "policies": [
                    {"policy_id": "scheduler_support_cache_aware", "steps": [
                        {"step_id": "step-001-rag-cold", "workload_id": "multimodal_rag", "selected_manifest_id": "multimodal-rag-mixed-cpu", "measured_latency_ms": 6390.8},
                    ]}
                ]
            },
            refresh_stream_report={
                "policies": [
                    {"policy_id": "scheduler_support_cache_aware", "steps": [
                        {"step_id": "step-001-rag-cold", "workload_id": "multimodal_rag", "selected_manifest_id": "multimodal-rag-mixed-cpu", "measured_latency_ms": 6385.1},
                    ]}
                ]
            },
            mixed_stream_pressure_report={
                "rows": [
                    {"policy_id": "scheduler_support_cache_aware", "step_id": "step-001-rag-cold", "mean_latency_ms": 11410.1, "latency_spread_ms": 25.6}
                ]
            },
        )
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["row_count"], 1)
        self.assertEqual(report["rows"][0]["selected_manifest_id"], "multimodal-rag-mixed-cpu")

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "step_id": "step-001-rag-cold",
                    "workload_id": "multimodal_rag",
                    "selected_manifest_id": "multimodal-rag-mixed-cpu",
                    "base_latency_ms": 6390.8,
                    "refresh_latency_ms": 6385.1,
                    "refresh_delta_ms": -5.7,
                    "refresh_delta_pct": -0.09,
                    "holdout_mean_latency_ms": 11410.1,
                    "holdout_spread_ms": 25.6,
                }
            ],
            "summary": {"stable_manifest_count": 1, "max_refresh_delta_pct": 0.09},
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "rows.csv").is_file())
            self.assertTrue((out / "report.md").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["row_count"], 1)


if __name__ == "__main__":
    unittest.main()
