import pathlib
import subprocess
import sys
import tempfile
import unittest
import json


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from paper.autoresearch import (
    AutoresearchController,
    AutoresearchLoopConfig,
    LoopOutput,
    StaticLoopBackend,
)


class AutoresearchControllerTest(unittest.TestCase):
    def test_controller_enforces_minimum_25_loops(self):
        backend = StaticLoopBackend(
            outputs=[
                LoopOutput(
                    critique="c",
                    idea="i",
                    experiment="e",
                    implementation_delta="d",
                    decision="accept",
                    changed_metrics=True,
                )
            ]
        )
        controller = AutoresearchController(
            backend=backend,
            config=AutoresearchLoopConfig(min_loops=25, max_loops=25),
        )

        ledger = controller.run(
            current_claim="claim",
            architecture_summary="arch",
            backend_matrix={"fastvlm": "cpu,npu"},
            experiment_results={"best_scheduler_gain": 1.1},
            simulator_error_report={"latency_mape": 0.12},
            open_problems=["gpu"],
        )

        self.assertEqual(len(ledger.loops), 25)
        self.assertEqual(ledger.loops[0].role, "novelty_critic")
        self.assertEqual(ledger.loops[-1].index, 25)

    def test_controller_enters_measurement_pause_after_three_stalls(self):
        backend = StaticLoopBackend(
            outputs=[
                LoopOutput(
                    critique="same",
                    idea="same",
                    experiment="same",
                    implementation_delta="none",
                    decision="reject",
                    changed_metrics=False,
                )
            ]
        )
        controller = AutoresearchController(
            backend=backend,
            config=AutoresearchLoopConfig(min_loops=25, max_loops=25, stall_limit=3),
        )

        ledger = controller.run(
            current_claim="claim",
            architecture_summary="arch",
            backend_matrix={"fastvlm": "cpu,npu"},
            experiment_results={"best_scheduler_gain": 1.0},
            simulator_error_report={"latency_mape": 0.20},
            open_problems=["gpu"],
        )

        self.assertEqual(len(ledger.loops), 25)
        paused = [loop for loop in ledger.loops if loop.measurement_required]
        self.assertGreaterEqual(len(paused), 22)
        self.assertEqual(paused[0].index, 4)

    def test_cli_runs_end_to_end_for_25_loops(self):
        script_path = REPO_ROOT / "scripts" / "run_knobpilot_autoresearch.py"
        backend_path = pathlib.Path(__file__).resolve().parent / "mock_autoresearch_backend.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            backend_matrix_path = tmpdir_path / "backend_matrix.json"
            experiment_results_path = tmpdir_path / "experiment_results.json"
            simulator_error_path = tmpdir_path / "simulator_error.json"
            open_problems_path = tmpdir_path / "open_problems.json"
            output_path = tmpdir_path / "ledger.json"

            backend_matrix_path.write_text(json.dumps({"fastvlm": ["cpu", "npu"]}), encoding="utf-8")
            experiment_results_path.write_text(json.dumps({"best_scheduler_gain": 1.1}), encoding="utf-8")
            simulator_error_path.write_text(json.dumps({"latency_mape": 0.12}), encoding="utf-8")
            open_problems_path.write_text(json.dumps(["gpu"]), encoding="utf-8")

            subprocess.run(
                [
                    sys.executable,
                    str(script_path),
                    "--current-claim",
                    "claim",
                    "--architecture-summary",
                    "arch",
                    "--backend-matrix-json",
                    str(backend_matrix_path),
                    "--experiment-results-json",
                    str(experiment_results_path),
                    "--simulator-error-json",
                    str(simulator_error_path),
                    "--open-problems-json",
                    str(open_problems_path),
                    "--output-json",
                    str(output_path),
                    "--runner-cmd",
                    sys.executable,
                    str(backend_path),
                    "--min-loops",
                    "25",
                    "--max-loops",
                    "25",
                ],
                check=True,
            )

            payload = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["loops"]), 25)
            self.assertEqual(payload["loops"][0]["role"], "novelty_critic")
            self.assertEqual(payload["loops"][-1]["index"], 25)


if __name__ == "__main__":
    unittest.main()
