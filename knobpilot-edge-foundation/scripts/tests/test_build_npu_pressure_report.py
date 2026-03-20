import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_npu_pressure_report import build_report, write_report


class NpuPressureReportTest(unittest.TestCase):
    def test_build_report_summarizes_bounded_pressure_avoidance(self):
        report = build_report(
            ownership_report={
                "summary_by_workload": {
                    "multimodal_rag": {
                        "best_manifest_id": "multimodal-rag-mixed-cpu",
                        "best_measured_latency_ms": 6506.1,
                        "best_backend_pattern": "npu->cpu->npu",
                    }
                }
            },
            workload_comparisons=[
                {"workload_id": "multimodal_rag", "candidate_label": "multimodal-rag-mixed-cpu", "latency_speedup": 1.249},
            ],
            mixed_stream_pressure_report={
                "rows": [
                    {"policy_id": "scheduler_support_cache_aware", "workload_id": "multimodal_rag", "selected_manifest_id": "multimodal-rag-mixed-cpu", "latency_spread_ms": 25.6}
                ]
            },
        )
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["row_count"], 3)
        self.assertIn("bounded", report["summary"]["bounded_claim"])

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "signal_id": "baseline_winner",
                    "winner_manifest_id": "multimodal-rag-mixed-cpu",
                    "winner_backend_pattern": "npu->cpu->npu",
                    "value": 6506.1,
                    "interpretation": "bounded",
                }
            ],
            "summary": {"bounded_claim": "bounded"},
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
