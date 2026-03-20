import pathlib
import sys
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.run_live_device_heterogeneous_stage_decomposition import (
    summarize_workloads,
)


class HeterogeneousStageDecompositionTest(unittest.TestCase):
    def test_summarize_workloads_emits_backend_patterns_and_primary_breakdown(self):
        workloads = [
            {
                "workload_id": "voice_assistant",
                "manifest_id": "voice-assistant-hybrid-small",
                "status": "pass",
                "total_latency_ms": 644.907,
                "metadata": {
                    "primary_stage_ids": ["whisper.cpu", "gemma270.npu"],
                    "validation_stage_ids": ["gemma270.npu"],
                    "primary_latency_ms": 644.907,
                    "validation_latency_ms": 128.0,
                },
                "stages": [
                    {"stage_id": "whisper.cpu", "backend": "cpu", "latency_ms": 300.0},
                    {"stage_id": "gemma270.npu", "backend": "npu", "latency_ms": 344.907},
                    {"stage_id": "gemma270.npu", "backend": "npu", "latency_ms": 128.0},
                ],
            },
            {
                "workload_id": "vlm_one_shot",
                "manifest_id": "vlm-one-shot-cpu-small",
                "status": "pass",
                "total_latency_ms": 4847.4,
                "metadata": {
                    "primary_stage_ids": ["fastvlm.cpu"],
                    "validation_stage_ids": ["gemma270.npu", "gemma270.npu"],
                    "primary_latency_ms": 4847.4,
                    "validation_latency_ms": 200.0,
                },
                "stages": [
                    {"stage_id": "fastvlm.cpu", "backend": "cpu", "latency_ms": 4847.4},
                    {"stage_id": "gemma270.npu", "backend": "npu", "latency_ms": 100.0},
                    {"stage_id": "gemma270.npu", "backend": "npu", "latency_ms": 100.0},
                ],
            },
        ]
        transfer_by_manifest = {
            "voice-assistant-hybrid-small": 4.0,
            "vlm-one-shot-cpu-small": 26.0,
        }

        report = summarize_workloads(workloads=workloads, transfer_by_manifest=transfer_by_manifest)

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["row_count"], 2)
        voice = next(row for row in report["rows"] if row["manifest_id"] == "voice-assistant-hybrid-small")
        self.assertEqual(voice["backend_pattern"], "cpu->npu")
        self.assertEqual(voice["ownership_class"], "heterogeneous")
        self.assertAlmostEqual(voice["primary_latency_ms"], 644.907)
        self.assertAlmostEqual(voice["validation_latency_ms"], 128.0)
        self.assertAlmostEqual(voice["validation_share_pct"], 16.560854022540873)
        self.assertAlmostEqual(voice["predicted_transfer_mb"], 4.0)
        vlm = next(row for row in report["rows"] if row["manifest_id"] == "vlm-one-shot-cpu-small")
        self.assertEqual(vlm["ownership_class"], "homogeneous")
        self.assertAlmostEqual(vlm["validation_share_pct"], 3.9624361057177957)
        self.assertEqual(report["summary_by_workload"]["voice_assistant"]["best_manifest_id"], "voice-assistant-hybrid-small")


if __name__ == "__main__":
    unittest.main()
