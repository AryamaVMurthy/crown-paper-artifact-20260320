import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class IntervalAutoresearchTest(unittest.TestCase):
    def test_interval_autoresearch_cli_produces_10_minute_schedule(self):
        bundle_script = REPO_ROOT / "scripts" / "build_knobpilot_measured_bundle.py"
        runner_script = REPO_ROOT / "scripts" / "run_knobpilot_interval_autoresearch.py"
        backend_script = REPO_ROOT / "scripts" / "repo_seeded_autoresearch_backend.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "bundle"
            subprocess.run(
                [
                    sys.executable,
                    str(bundle_script),
                    "--output-dir",
                    str(output_dir),
                ],
                check=True,
            )

            schedule_path = output_dir / "autoresearch_interval_schedule.json"
            subprocess.run(
                [
                    sys.executable,
                    str(runner_script),
                    "--seed-json",
                    str(output_dir / "autoresearch_seed.json"),
                    "--output-json",
                    str(schedule_path),
                    "--runner-cmd",
                    sys.executable,
                    str(backend_script),
                    "--interval-minutes",
                    "10",
                    "--time-mode",
                    "simulate",
                    "--min-loops",
                    "25",
                    "--max-loops",
                    "25",
                    "--start-time",
                    "2026-03-16T10:00:00+05:30",
                ],
                check=True,
            )

            payload = json.loads(schedule_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["time_mode"], "simulate")
            self.assertEqual(payload["interval_minutes"], 10)
            self.assertEqual(len(payload["loops"]), 25)
            self.assertEqual(payload["loops"][0]["scheduled_at"], "2026-03-16T10:00:00+05:30")
            self.assertEqual(payload["loops"][1]["scheduled_at"], "2026-03-16T10:10:00+05:30")
            self.assertEqual(payload["loops"][-1]["scheduled_at"], "2026-03-16T14:00:00+05:30")

    def test_interval_autoresearch_cli_accepts_shell_style_runner_command(self):
        bundle_script = REPO_ROOT / "scripts" / "build_knobpilot_measured_bundle.py"
        runner_script = REPO_ROOT / "scripts" / "run_knobpilot_interval_autoresearch.py"
        backend_script = REPO_ROOT / "scripts" / "repo_seeded_autoresearch_backend.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "bundle"
            subprocess.run(
                [
                    sys.executable,
                    str(bundle_script),
                    "--output-dir",
                    str(output_dir),
                ],
                check=True,
            )

            schedule_path = output_dir / "autoresearch_interval_schedule.json"
            subprocess.run(
                [
                    sys.executable,
                    str(runner_script),
                    "--seed-json",
                    str(output_dir / "autoresearch_seed.json"),
                    "--output-json",
                    str(schedule_path),
                    "--runner-cmd",
                    f"{sys.executable} {backend_script}",
                    "--interval-minutes",
                    "10",
                    "--time-mode",
                    "simulate",
                    "--min-loops",
                    "25",
                    "--max-loops",
                    "25",
                    "--start-time",
                    "2026-03-16T10:00:00+05:30",
                ],
                check=True,
            )

            payload = json.loads(schedule_path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["loops"]), 25)


if __name__ == "__main__":
    unittest.main()
