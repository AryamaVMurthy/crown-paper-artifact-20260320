import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class EndToEndRunnerTest(unittest.TestCase):
    def test_end_to_end_runner_emits_complete_bundle_tree(self):
        script_path = REPO_ROOT / "scripts" / "run_knobpilot_end_to_end.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "run"
            subprocess.run(
                [
                    sys.executable,
                    str(script_path),
                    "--output-dir",
                    str(output_dir),
                ],
                check=True,
            )

            default_bundle = output_dir / "default_bundle"
            measured_bundle = output_dir / "measured_bundle"
            status_json = output_dir / "status.json"
            status_md = output_dir / "status.md"
            acceptance_json = output_dir / "acceptance_report.json"
            acceptance_md = output_dir / "acceptance_report.md"

            self.assertTrue((default_bundle / "registry.json").is_file())
            self.assertTrue((measured_bundle / "simulator_verification.json").is_file())
            self.assertTrue((measured_bundle / "acceptance_report.json").is_file())
            self.assertTrue((measured_bundle / "autoresearch_ledger.json").is_file())
            self.assertTrue((measured_bundle / "autoresearch_interval_schedule.json").is_file())
            self.assertTrue(status_json.is_file())
            self.assertTrue(status_md.is_file())
            self.assertTrue(acceptance_json.is_file())
            self.assertTrue(acceptance_md.is_file())

            status = json.loads(status_json.read_text(encoding="utf-8"))
            self.assertEqual(status["simulator_status"], "calibrated_variant_holdout")
            self.assertEqual(status["acceptance_status"], "pass")
            self.assertEqual(status["acceptance_fail_count"], 0)
            self.assertIsNotNone(status["variant_latency_mape"])
            self.assertIsNotNone(status["variant_top3_recall"])
            self.assertEqual(status["calibrated_workload_comparisons"], 3)
            self.assertEqual(status["fully_calibrated_selected_manifests"], 3)
            self.assertEqual(status["selected_manifest_fallbacks"], 0)
            self.assertEqual(status["autoresearch_loops"], 25)
            self.assertEqual(status["measurement_required_loops"], 0)
            self.assertEqual(status["variant_observations"], 6)
            self.assertEqual(status["stage_verification_rows"], 10)
            self.assertEqual(status["live_device_status"], "not_run")
            self.assertEqual(status["live_device_gqa_study_case_count"], 0)
            self.assertEqual(status["live_device_holdout_status"], "not_run")
            self.assertEqual(status["live_device_holdout_gqa_study_case_count"], 0)
            self.assertEqual(status["selected_manifests"]["vlm_one_shot"], "vlm-one-shot-cpu-small")
            self.assertEqual(
                status["selected_manifests"]["voice_assistant"],
                "voice-assistant-hybrid-small",
            )
            self.assertEqual(
                status["selected_manifests"]["multimodal_rag"],
                "multimodal-rag-mixed-cpu",
            )


if __name__ == "__main__":
    unittest.main()
