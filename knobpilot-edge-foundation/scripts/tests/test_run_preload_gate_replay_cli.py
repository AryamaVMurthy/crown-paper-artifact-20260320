import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

from eval.live_scheduler_streams import StreamPolicy


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "run_preload_gate_replay.py"
    spec = importlib.util.spec_from_file_location("run_preload_gate_replay", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunPreloadGateReplayCLITest(unittest.TestCase):
    def test_cli_applies_metadata_overrides_and_writes_summary(self):
        module = load_module()
        source_report = {
            "status": "pass",
            "policies": [
                {
                    "policy_id": "scheduler_support_warmset_budgeted",
                    "steps": [
                        {
                            "step_id": "step-001-voice-cold",
                            "workload_id": "voice_assistant",
                            "queue_depth": 1,
                            "thermal_headroom": 0.8,
                            "selected_manifest_id": "voice-assistant-hybrid-small",
                            "measured_latency_ms": 3886.727,
                            "preload_total_latency_ms": 8653.873,
                            "executed_preloads": ["voice-assistant-npu-small"],
                            "planned_preloads": ["whisper.npu"],
                            "selected_estimate": {"total_latency_ms": 696.864},
                            "effective_hot_stage_ids_before": [],
                            "effective_warm_stage_states_before": [],
                            "upcoming_stage_ids": ["whisper.cpu", "gemma270.npu", "whisper.npu"],
                            "selected_manifest_metadata": {},
                        }
                    ],
                    "total_latency_ms": 12540.6,
                }
            ],
        }

        fake_replay = {
            "status": "pass",
            "baseline_total_latency_ms": 12540.6,
            "counterfactual_total_latency_ms": 3886.727,
            "speedup_vs_baseline": 3.226477,
            "suppressed_preload_count": 1,
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            source_path = tmpdir_path / "report.json"
            source_path.write_text(json.dumps(source_report), encoding="utf-8")
            output_dir = tmpdir_path / "replay"
            with mock.patch.object(
                module,
                "build_default_stream_policies",
                return_value=(
                    StreamPolicy(
                        policy_id="scheduler_support_warmset_budgeted",
                        selection_mode="scheduler",
                        candidate_manifests={},
                        cache_aware=True,
                        metadata={},
                    ),
                ),
            ), mock.patch.object(
                module,
                "replay_preload_gate_from_report_policy",
                return_value=fake_replay,
            ) as replay_mock:
                rc = module.main(
                    [
                        "--source-report",
                        str(source_path),
                        "--policy-id",
                        "scheduler_support_warmset_budgeted",
                        "--output-dir",
                        str(output_dir),
                        "--preload-min-queue-depth",
                        "2",
                        "--preload-min-net-benefit-ms",
                        "1000",
                    ]
                )

            self.assertEqual(rc, 0)
            replay_mock.assert_called_once()
            kwargs = replay_mock.call_args.kwargs
            self.assertEqual(kwargs["policy"].policy_id, "scheduler_support_warmset_budgeted")
            self.assertEqual(kwargs["policy"].metadata["preload_min_queue_depth"], 2)
            self.assertEqual(kwargs["policy"].metadata["preload_min_net_benefit_ms"], 1000.0)
            summary = json.loads((output_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["policy_id"], "scheduler_support_warmset_budgeted")
            self.assertAlmostEqual(summary["speedup_vs_baseline"], 3.226477)


if __name__ == "__main__":
    unittest.main()
