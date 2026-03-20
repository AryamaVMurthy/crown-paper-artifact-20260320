import pathlib
import sys
import tempfile
import unittest
from unittest import mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_scheduler_streams import (
    StreamPolicy,
    StreamRequest,
    run_rotating_isolated_live_scheduler_stream_holdout,
)


class LiveSchedulerHoldoutFairnessTest(unittest.TestCase):
    def test_rotating_isolated_holdout_runs_each_policy_separately_and_rotates_order(self):
        def fake_report(policy_id: str, latency: float) -> dict[str, object]:
            return {
                "status": "pass",
                "policy_count": 1,
                "failing_policy_count": 0,
                "stream_length": 1,
                "policies": [
                    {
                        "policy_id": policy_id,
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": policy_id,
                        "status": "pass",
                        "failed_step_id": None,
                        "failure_reason": None,
                        "total_latency_ms": latency,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "voice_assistant",
                                "selected_manifest_id": "voice-assistant-hybrid-small",
                                "oracle_best_manifest_id": None,
                                "status": "pass",
                                "measured_latency_ms": latency,
                                "prediction_error_ms": 0.0,
                                "regret_ms": None,
                                "hot_stage_ids_after": ["gemma270.npu"],
                            }
                        ],
                    }
                ],
            }

        fake_reports = [
            fake_report("cache", 101.0),
            fake_report("warmset", 99.0),
            fake_report("warmset", 100.0),
            fake_report("cache", 102.0),
        ]

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.evaluate_live_scheduler_stream",
            side_effect=fake_reports,
        ) as eval_mock, mock.patch(
            "eval.live_scheduler_streams.time.sleep",
        ) as sleep_mock:
            output_dir = pathlib.Path(tmpdir)
            report = run_rotating_isolated_live_scheduler_stream_holdout(
                stream_requests=(StreamRequest(step_id="step-001", workload_id="voice_assistant"),),
                policies=(
                    StreamPolicy(
                        policy_id="cache",
                        selection_mode="scheduler",
                        candidate_manifests={},
                    ),
                    StreamPolicy(
                        policy_id="warmset",
                        selection_mode="scheduler",
                        candidate_manifests={},
                    ),
                ),
                output_dir=output_dir,
                repeat_count=2,
                cooldown_seconds=3.0,
                measure_step_oracle=False,
                scheduler=mock.Mock(),
            )
            self.assertEqual(eval_mock.call_count, 4)
            observed_policies = [
                call.kwargs["policies"][0].policy_id
                for call in eval_mock.call_args_list
            ]
            self.assertEqual(observed_policies, ["cache", "warmset", "warmset", "cache"])
            sleep_mock.assert_called_once_with(3.0)
            self.assertEqual(report["repeat_count"], 2)
            self.assertEqual(report["pass_count"], 2)
            self.assertEqual(report["fail_count"], 0)
            self.assertEqual(report["runs"][0]["order"], ["cache", "warmset"])
            self.assertEqual(report["runs"][1]["order"], ["warmset", "cache"])
            policy_means = {
                row["policy_id"]: row["total_latency_ms"]["mean"]
                for row in report["policies"]
            }
            self.assertEqual(policy_means["cache"], 101.5)
            self.assertEqual(policy_means["warmset"], 99.5)
            self.assertTrue((output_dir / "holdout_report.json").is_file())
            self.assertTrue((output_dir / "holdout_report.md").is_file())
