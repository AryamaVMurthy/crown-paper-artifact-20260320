import csv
import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_heterogeneous_stage_ownership_report import build_report, write_report


class HeterogeneousStageOwnershipReportTest(unittest.TestCase):
    def test_build_report_filters_degenerate_rows_and_summarizes_best_per_workload(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = pathlib.Path(tmpdir)
            voice_report = tmp / "voice_report.json"
            voice_report.write_text(
                json.dumps(
                    {
                        "status": "pass",
                        "workloads": [
                            {
                                "workload_id": "voice_assistant",
                                "candidates": [
                                    {
                                        "manifest_id": "voice-assistant-cpu-small",
                                        "policy": "static_cpu",
                                        "stage_ids": ["whisper.cpu", "gemma270.cpu"],
                                        "predicted_latency_ms": 1154.4,
                                        "predicted_transfer_mb": 4.0,
                                        "measured_latency_ms": 1474.3,
                                        "selected_by_scheduler": False,
                                        "measured_best": False,
                                    },
                                    {
                                        "manifest_id": "voice-assistant-hybrid-small",
                                        "policy": "support_aware",
                                        "stage_ids": ["whisper.cpu", "gemma270.npu"],
                                        "predicted_latency_ms": 696.8,
                                        "predicted_transfer_mb": 4.0,
                                        "measured_latency_ms": 644.9,
                                        "selected_by_scheduler": True,
                                        "measured_best": True,
                                    },
                                    {
                                        "manifest_id": "voice-bad",
                                        "policy": "broken",
                                        "stage_ids": ["whisper.cpu", "gemma270.npu"],
                                        "predicted_latency_ms": 0.0,
                                        "predicted_transfer_mb": None,
                                        "measured_latency_ms": 0.0,
                                        "selected_by_scheduler": False,
                                        "measured_best": False,
                                    },
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            rag_report = tmp / "rag_report.json"
            rag_report.write_text(
                json.dumps(
                    {
                        "status": "pass",
                        "workloads": [
                            {
                                "workload_id": "multimodal_rag",
                                "candidates": [
                                    {
                                        "manifest_id": "multimodal-rag-mixed-gpu",
                                        "policy": "support_aware",
                                        "stage_ids": ["fastvlm.npu", "embeddinggemma.gpu", "gemma270.npu"],
                                        "predicted_latency_ms": 8480.6,
                                        "predicted_transfer_mb": 38.5,
                                        "measured_latency_ms": 8248.3,
                                        "selected_by_scheduler": False,
                                        "measured_best": False,
                                    },
                                    {
                                        "manifest_id": "multimodal-rag-mixed-cpu",
                                        "policy": "fallback_retrieval_cpu",
                                        "stage_ids": ["fastvlm.npu", "embeddinggemma.cpu", "gemma270.npu"],
                                        "predicted_latency_ms": 6760.0,
                                        "predicted_transfer_mb": 30.0,
                                        "measured_latency_ms": 6506.1,
                                        "selected_by_scheduler": False,
                                        "measured_best": True,
                                    },
                                ],
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )

            report = build_report([voice_report, rag_report])

            self.assertEqual(report["status"], "pass")
            self.assertEqual(len(report["rows"]), 4)
            voice_rows = [row for row in report["rows"] if row["workload_id"] == "voice_assistant"]
            self.assertEqual(len(voice_rows), 2)
            hybrid = next(row for row in voice_rows if row["manifest_id"] == "voice-assistant-hybrid-small")
            self.assertEqual(hybrid["ownership_class"], "heterogeneous")
            self.assertEqual(hybrid["backend_pattern"], "cpu->npu")
            self.assertEqual(report["summary_by_workload"]["voice_assistant"]["best_manifest_id"], "voice-assistant-hybrid-small")
            self.assertEqual(report["summary_by_workload"]["multimodal_rag"]["best_manifest_id"], "multimodal-rag-mixed-cpu")

    def test_write_report_emits_json_markdown_and_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = pathlib.Path(tmpdir)
            report = {
                "status": "pass",
                "row_count": 1,
                "rows": [
                    {
                        "workload_id": "voice_assistant",
                        "manifest_id": "voice-assistant-hybrid-small",
                        "policy": "support_aware",
                        "stage_ids": ["whisper.cpu", "gemma270.npu"],
                        "stage_count": 2,
                        "ownership_class": "heterogeneous",
                        "backend_pattern": "cpu->npu",
                        "predicted_latency_ms": 696.8,
                        "predicted_transfer_mb": 4.0,
                        "measured_latency_ms": 644.9,
                        "selected_by_scheduler": True,
                        "measured_best": True,
                        "source_report_path": "voice.json",
                    }
                ],
                "summary_by_workload": {
                    "voice_assistant": {
                        "best_manifest_id": "voice-assistant-hybrid-small",
                        "best_measured_latency_ms": 644.9,
                        "best_backend_pattern": "cpu->npu",
                        "ownership_class": "heterogeneous",
                    }
                },
            }

            write_report(output_dir=tmp, report=report)

            self.assertTrue((tmp / "report.json").exists())
            self.assertTrue((tmp / "report.md").exists())
            self.assertTrue((tmp / "rows.csv").exists())
            with (tmp / "rows.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["backend_pattern"], "cpu->npu")


if __name__ == "__main__":
    unittest.main()
