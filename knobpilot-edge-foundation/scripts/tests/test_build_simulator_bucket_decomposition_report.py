import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_simulator_bucket_decomposition_report import build_report, write_report


class SimulatorBucketDecompositionReportTest(unittest.TestCase):
    def test_build_report_maps_scheduler_relevant_buckets(self):
        simulator_error = {
            "stage_results": [
                {"stage_id": "fastvlm.cpu", "latency_ape": 14.2, "source": "docs/reports/live_scheduler_baselines_vlm_20260316/report.json"},
                {"stage_id": "fastvlm.npu", "latency_ape": 20.9, "source": "docs/reports/live_scheduler_baselines_vlm_20260316/report.json"},
                {"stage_id": "embeddinggemma.cpu", "latency_ape": 0.95, "source": "docs/reports/litert_matrix_20260315_status_workspace.md"},
                {"stage_id": "embeddinggemma.gpu", "latency_ape": 0.98, "source": "docs/reports/litert_matrix_20260315_status_workspace.md"},
                {"stage_id": "gemma1b.cpu", "latency_ape": 0.85, "source": "docs/reports/litert_matrix_20260315_status_workspace.md"},
                {"stage_id": "whisper.cpu", "latency_ape": 0.37, "source": "benchmarks/stt_matrix_20260315/logs/whisperkit_cpu_connected_strict_20260315.log"},
            ]
        }
        simulator_verification = {
            "robustness_scenarios": [
                {"scenario_id": "nominal", "decisions": [{"workload_id": "vlm_one_shot", "selected_manifest_id": "vlm-one-shot-cpu-small", "latency_ms": 4847.4}, {"workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "latency_ms": 680.8}]},
                {"scenario_id": "thermal_pressure", "decisions": [{"workload_id": "vlm_one_shot", "selected_manifest_id": "vlm-one-shot-cpu-small", "latency_ms": 4869.4}, {"workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "latency_ms": 724.8}]},
                {"scenario_id": "queue_backlog", "decisions": [{"workload_id": "vlm_one_shot", "selected_manifest_id": "vlm-one-shot-cpu-small", "latency_ms": 4867.4}, {"workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "latency_ms": 720.8}]},
            ]
        }

        report = build_report(simulator_error=simulator_error, simulator_verification=simulator_verification)

        self.assertEqual(report["status"], "pass")
        state_bucket = next(row for row in report["error_buckets"] if row["bucket_id"] == "state_proxy")
        self.assertAlmostEqual(state_bucket["mean_latency_ape"], 17.55)
        transfer_bucket = next(row for row in report["error_buckets"] if row["bucket_id"] == "transfer_retrieval")
        self.assertEqual(transfer_bucket["sample_count"], 2)
        support_bucket = next(row for row in report["error_buckets"] if row["bucket_id"] == "support_feasibility")
        self.assertEqual(support_bucket["sample_count"], 0)
        scenario_bucket = next(row for row in report["scenario_buckets"] if row["bucket_id"] == "pressure_sensitivity")
        self.assertEqual(scenario_bucket["stable_workload_count"], 2)

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "error_buckets": [
                {"bucket_id": "state_proxy", "sample_count": 2, "mean_latency_ape": 17.5, "max_latency_ape": 20.0, "interpretation": "high"},
            ],
            "scenario_buckets": [
                {"bucket_id": "pressure_sensitivity", "scenario_count": 3, "stable_workload_count": 2, "mean_pressure_delta_pct": 0.04, "interpretation": "stable winners"},
            ],
            "summary": {"headline": "ok"},
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "error_buckets.csv").is_file())
            self.assertTrue((out / "scenario_buckets.csv").is_file())
            self.assertTrue((out / "report.md").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "pass")


if __name__ == "__main__":
    unittest.main()
