import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_mixed_stream_pressure_report import build_report, write_report


class MixedStreamPressureReportTest(unittest.TestCase):
    def test_build_report_summarizes_stable_mixed_stream_choices(self):
        holdout_report = {
            "repeat_count": 3,
            "policies": [
                {
                    "policy_id": "scheduler_support_cache_aware",
                    "pass_rate": 1.0,
                    "total_latency_ms": {"min": 28511.8, "mean": 28521.1, "max": 28536.7},
                    "steps": [
                        {
                            "workload_id": "multimodal_rag",
                            "step_id": "step-001-rag-cold",
                            "selected_manifest_ids": ["multimodal-rag-mixed-cpu"],
                            "stable_selected_manifest": True,
                            "repeat_count": 3,
                            "measured_latency_ms": {"min": 11395.2, "mean": 11410.1, "max": 11420.8},
                        },
                        {
                            "workload_id": "voice_assistant",
                            "step_id": "step-003-voice-after-vlm",
                            "selected_manifest_ids": ["voice-assistant-hybrid-small"],
                            "stable_selected_manifest": True,
                            "repeat_count": 3,
                            "measured_latency_ms": {"min": 1286.0, "mean": 1295.7, "max": 1313.8},
                        },
                    ],
                },
                {
                    "policy_id": "scheduler_support_warmset_preload",
                    "pass_rate": 1.0,
                    "total_latency_ms": {"min": 37680.0, "mean": 37729.6, "max": 37781.2},
                    "steps": [
                        {
                            "workload_id": "multimodal_rag",
                            "step_id": "step-001-rag-cold",
                            "selected_manifest_ids": ["multimodal-rag-mixed-cpu"],
                            "stable_selected_manifest": True,
                            "repeat_count": 3,
                            "measured_latency_ms": {"min": 11370.0, "mean": 11389.4, "max": 11405.1},
                        }
                    ],
                },
            ],
        }

        report = build_report(holdout_report=holdout_report)

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["summary"]["policy_count"], 2)
        self.assertTrue(report["summary"]["reference_steps_all_stable"])
        self.assertEqual(report["summary"]["summary_by_policy"][0]["policy_id"], "scheduler_support_cache_aware")
        voice_row = next(row for row in report["rows"] if row["workload_id"] == "voice_assistant")
        self.assertEqual(voice_row["selected_manifest_id"], "voice-assistant-hybrid-small")

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "policy_id": "scheduler_support_cache_aware",
                    "workload_id": "voice_assistant",
                    "step_id": "step-003-voice-after-vlm",
                    "selected_manifest_id": "voice-assistant-hybrid-small",
                    "stable_selected_manifest": True,
                    "repeat_count": 3,
                    "mean_latency_ms": 1295.7,
                    "min_latency_ms": 1286.0,
                    "max_latency_ms": 1313.8,
                    "latency_spread_ms": 27.8,
                }
            ],
            "summary": {
                "policy_count": 1,
                "repeat_count": 3,
                "reference_policy": "scheduler_support_cache_aware",
                "reference_step_count": 1,
                "reference_steps_all_stable": True,
                "summary_by_policy": [
                    {
                        "policy_id": "scheduler_support_cache_aware",
                        "pass_rate": 1.0,
                        "all_step_manifests_stable": True,
                        "total_mean_latency_ms": 28521.1,
                        "total_latency_spread_ms": 24.9,
                    }
                ],
            },
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "rows.csv").is_file())
            self.assertTrue((out / "report.md").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["reference_policy"], "scheduler_support_cache_aware")


if __name__ == "__main__":
    unittest.main()
