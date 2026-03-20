import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_voice_reset_stream_report import build_report, write_report


class VoiceResetStreamReportTest(unittest.TestCase):
    def test_build_report_summarizes_reset_stream_stability(self):
        stream_report = {
            "policies": [
                {
                    "policy_id": "scheduler_support_cache_aware",
                    "status": "pass",
                    "steps": [
                        {"step_id": "step-001-voice-cold", "workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 664.79, "regret_ms": 0.0, "status": "pass"},
                        {"step_id": "step-002-voice-reset", "workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 689.29, "regret_ms": 0.0, "status": "pass"},
                        {"step_id": "step-003-voice-reset", "workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 677.29, "regret_ms": 0.0, "status": "pass"},
                    ],
                },
                {
                    "policy_id": "static_isolated_best",
                    "status": "pass",
                    "steps": [
                        {"step_id": "step-001-voice-cold", "workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 663.12, "regret_ms": 0.0, "status": "pass"},
                        {"step_id": "step-002-voice-reset", "workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 677.62, "regret_ms": 0.0, "status": "pass"},
                        {"step_id": "step-003-voice-reset", "workload_id": "voice_assistant", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 674.36, "regret_ms": 0.0, "status": "pass"},
                    ],
                },
            ]
        }

        report = build_report(stream_report=stream_report)

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["row_count"], 4)
        self.assertEqual(report["summary"]["reset_step_count"], 4)
        self.assertEqual(report["summary"]["stable_manifest_id"], "voice-assistant-hybrid-small")
        self.assertEqual(report["summary"]["all_reset_regret_zero"], True)

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "rows": [
                {
                    "policy_id": "scheduler_support_cache_aware",
                    "step_id": "step-002-voice-reset",
                    "selected_manifest_id": "voice-assistant-hybrid-small",
                    "measured_latency_ms": 689.29,
                    "regret_ms": 0.0,
                }
            ],
            "summary": {
                "reset_step_count": 1,
                "stable_manifest_id": "voice-assistant-hybrid-small",
                "all_reset_regret_zero": True,
                "mean_reset_latency_ms": 689.29,
            },
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "rows.csv").is_file())
            self.assertTrue((out / "report.md").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["stable_manifest_id"], "voice-assistant-hybrid-small")


if __name__ == "__main__":
    unittest.main()
