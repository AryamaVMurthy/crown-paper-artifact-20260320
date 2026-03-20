import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_simulator_error_decomposition_report import build_report, write_report


class SimulatorErrorDecompositionReportTest(unittest.TestCase):
    def test_build_report_groups_stage_error_and_scenario_stability(self):
        simulator_error = {
            "latency_mape": 4.03,
            "memory_mape": 0.54,
            "variant_best_match_rate": 1.0,
            "variant_top3_recall": 1.0,
            "variant_latency_mape": 0.17,
            "stage_results": [
                {
                    "stage_id": "fastvlm.cpu",
                    "backend": "cpu",
                    "latency_ape": 14.2,
                    "memory_ape": None,
                    "source": "/tmp/live_scheduler_baselines_vlm_20260316/report.json",
                },
                {
                    "stage_id": "fastvlm.npu",
                    "backend": "npu",
                    "latency_ape": 20.9,
                    "memory_ape": None,
                    "source": "/tmp/live_scheduler_baselines_vlm_20260316/report.json",
                },
                {
                    "stage_id": "embeddinggemma.gpu",
                    "backend": "gpu",
                    "latency_ape": 0.98,
                    "memory_ape": None,
                    "source": "/tmp/litert_matrix_20260315_status_workspace.md",
                },
                {
                    "stage_id": "whisper.cpu",
                    "backend": "cpu",
                    "latency_ape": 0.37,
                    "memory_ape": None,
                    "source": "/tmp/whisperkit_cpu_connected_strict_20260315.log",
                },
                {
                    "stage_id": "gemma1b.cpu",
                    "backend": "cpu",
                    "latency_ape": 0.85,
                    "memory_ape": 0.54,
                    "source": "/tmp/litert_matrix_20260315_status_workspace.md",
                },
            ],
        }
        simulator_verification = {
            "robustness_scenarios": [
                {
                    "scenario_id": "nominal",
                    "decisions": [
                        {"workload_id": "vlm_one_shot", "selected_manifest_id": "vlm-one-shot-cpu-small"},
                        {"workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small"},
                    ],
                },
                {
                    "scenario_id": "warm_cache",
                    "decisions": [
                        {"workload_id": "vlm_one_shot", "selected_manifest_id": "vlm-one-shot-cpu-small"},
                        {"workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small"},
                    ],
                },
            ],
        }
        workload_comparisons = [
            {"workload_id": "vlm_one_shot", "latency_speedup": 1.0},
            {"workload_id": "voice_assistant", "latency_speedup": 1.67},
            {"workload_id": "multimodal_rag", "latency_speedup": 1.24},
        ]

        report = build_report(
            simulator_error=simulator_error,
            simulator_verification=simulator_verification,
            workload_comparisons=workload_comparisons,
        )

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["summary"]["scenario_stability"]["stable_workload_count"], 2)
        self.assertEqual(report["summary"]["scenario_stability"]["workload_count"], 2)
        self.assertEqual(report["summary"]["comparison_direction_preserved_count"], 3)
        stage_group = next(row for row in report["stage_groups"] if row["group_id"] == "fastvlm")
        self.assertEqual(stage_group["source_family"], "live_workload_proxy")
        self.assertAlmostEqual(stage_group["mean_latency_ape"], 17.55)
        source_group = next(row for row in report["source_groups"] if row["source_family"] == "litert_matrix")
        self.assertEqual(source_group["sample_count"], 2)

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "stage_groups": [
                {
                    "group_id": "fastvlm",
                    "source_family": "live_workload_proxy",
                    "sample_count": 2,
                    "mean_latency_ape": 17.5,
                    "max_latency_ape": 20.0,
                    "mean_memory_ape": "",
                }
            ],
            "source_groups": [],
            "summary": {
                "scenario_stability": {"stable_workload_count": 1, "workload_count": 1, "scenario_count": 2},
                "comparison_direction_preserved_count": 1,
                "comparison_count": 1,
            },
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "stage_groups.csv").is_file())
            self.assertTrue((out / "source_groups.csv").is_file())
            self.assertTrue((out / "report.md").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "pass")


if __name__ == "__main__":
    unittest.main()
