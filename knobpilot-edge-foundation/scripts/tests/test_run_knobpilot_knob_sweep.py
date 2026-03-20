import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


class RunKnobSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_surface_artifacts(self):
        script_path = REPO_ROOT / "scripts" / "run_knobpilot_knob_sweep.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "knob_sweep"
            subprocess.run(
                [
                    sys.executable,
                    str(script_path),
                    "--output-dir",
                    str(output_dir),
                ],
                check=True,
            )

            self.assertTrue((output_dir / "summary.json").is_file())
            self.assertTrue((output_dir / "surface.csv").is_file())
            self.assertTrue((output_dir / "report.md").is_file())
            self.assertTrue((output_dir / "report.html").is_file())

            summary = json.loads((output_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["scenario_count"], 4)
            self.assertEqual(summary["workload_count"], 3)
            self.assertGreater(summary["row_count"], 1000)
            self.assertIn("nominal", summary["scenarios"])
            self.assertIn("vlm_one_shot", summary["scenarios"]["nominal"]["workloads"])


if __name__ == "__main__":
    unittest.main()
