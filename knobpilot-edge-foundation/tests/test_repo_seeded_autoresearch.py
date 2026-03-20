import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class RepoSeededAutoresearchTest(unittest.TestCase):
    def test_repo_seeded_backend_returns_structured_json(self):
        backend_script = REPO_ROOT / "scripts" / "repo_seeded_autoresearch_backend.py"
        payload = {
            "role": "novelty_critic",
            "prompt": "Prompt",
            "loop_index": 1,
            "prior_loops": [],
            "context": {
                "current_claim": "claim",
                "architecture_summary": "arch",
                "backend_matrix": {
                    "FastVLM-0.5B": {"cpu": "PASS", "gpu": "FAIL", "npu": "PASS"},
                },
                "experiment_results": {
                    "best_visual_ttft_speedup": 2.77,
                    "gqa_accuracy_delta": 0.248,
                    "measured_findings": [],
                },
                "simulator_error_report": {
                    "status": "insufficient_holdout_coverage",
                },
                "open_problems": ["gpu_qualification"],
            },
        }

        result = subprocess.run(
            [sys.executable, str(backend_script)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=True,
        )

        decoded = json.loads(result.stdout)
        self.assertEqual(set(decoded), {
            "changed_metrics",
            "critique",
            "decision",
            "experiment",
            "idea",
            "implementation_delta",
        })
        self.assertTrue(decoded["decision"])

    def test_autoresearch_cli_runs_25_loops_with_repo_seeded_backend(self):
        bundle_script = REPO_ROOT / "scripts" / "build_knobpilot_measured_bundle.py"
        runner_script = REPO_ROOT / "scripts" / "run_knobpilot_autoresearch.py"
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

            ledger_path = output_dir / "autoresearch_ledger.json"
            seed = json.loads((output_dir / "autoresearch_seed.json").read_text(encoding="utf-8"))

            subprocess.run(
                [
                    sys.executable,
                    str(runner_script),
                    "--current-claim",
                    seed["current_claim"],
                    "--architecture-summary",
                    seed["architecture_summary"],
                    "--backend-matrix-json",
                    str(output_dir / "backend_matrix.json"),
                    "--experiment-results-json",
                    str(output_dir / "experiment_results.json"),
                    "--simulator-error-json",
                    str(output_dir / "simulator_error.json"),
                    "--open-problems-json",
                    str(output_dir / "open_problems.json"),
                    "--output-json",
                    str(ledger_path),
                    "--runner-cmd",
                    sys.executable,
                    str(backend_script),
                    "--min-loops",
                    "25",
                    "--max-loops",
                    "25",
                ],
                check=True,
            )

            ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
            self.assertEqual(len(ledger["loops"]), 25)
            changed = sum(1 for loop in ledger["loops"] if loop["output"]["changed_metrics"])
            measurement_required = sum(1 for loop in ledger["loops"] if loop["measurement_required"])
            self.assertEqual(changed, 25)
            self.assertEqual(measurement_required, 0)


if __name__ == "__main__":
    unittest.main()
