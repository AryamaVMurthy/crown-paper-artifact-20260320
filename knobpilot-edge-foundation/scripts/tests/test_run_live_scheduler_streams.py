import importlib.util
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "run_live_scheduler_streams.py"
    spec = importlib.util.spec_from_file_location("run_live_scheduler_streams", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveSchedulerStreamsScriptTest(unittest.TestCase):
    def test_cli_runs_default_stream_experiment(self):
        module = load_module()
        fake_report = {"status": "pass", "policy_count": 4}

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module,
            "evaluate_live_scheduler_stream",
            return_value=fake_report,
        ) as eval_mock:
            rc = module.main(["--output-dir", str(pathlib.Path(tmpdir) / "stream_report")])

        self.assertEqual(rc, 0)
        eval_mock.assert_called_once()
        kwargs = eval_mock.call_args.kwargs
        self.assertEqual(len(kwargs["stream_requests"]), 4)
        self.assertEqual(len(kwargs["policies"]), 15)
        self.assertTrue(kwargs["measure_step_oracle"])

    def test_cli_can_disable_per_step_oracle(self):
        module = load_module()

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module,
            "evaluate_live_scheduler_stream",
            return_value={"status": "pass"},
        ) as eval_mock:
            rc = module.main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "stream_report"),
                    "--no-measure-step-oracle",
                ]
            )

        self.assertEqual(rc, 0)
        self.assertFalse(eval_mock.call_args.kwargs["measure_step_oracle"])

    def test_cli_uses_holdout_runner_when_repeat_count_is_greater_than_one(self):
        module = load_module()

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module,
            "run_live_scheduler_stream_holdout",
            return_value={"status": "pass"},
        ) as holdout_mock, mock.patch.object(
            module,
            "evaluate_live_scheduler_stream",
            return_value={"status": "pass"},
        ) as eval_mock:
            rc = module.main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "stream_report"),
                    "--repeat-count",
                    "3",
                    "--cooldown-seconds",
                    "5",
                ]
            )

        self.assertEqual(rc, 0)
        holdout_mock.assert_called_once()
        self.assertFalse(eval_mock.called)
        kwargs = holdout_mock.call_args.kwargs
        self.assertEqual(kwargs["repeat_count"], 3)
        self.assertEqual(kwargs["cooldown_seconds"], 5.0)

    def test_cli_accepts_named_stream_scenario(self):
        module = load_module()

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module,
            "evaluate_live_scheduler_stream",
            return_value={"status": "pass"},
        ) as eval_mock:
            rc = module.main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "stream_report"),
                    "--scenario",
                    "voice_repeat_hot",
                ]
            )

        self.assertEqual(rc, 0)
        stream_requests = eval_mock.call_args.kwargs["stream_requests"]
        self.assertEqual([request.workload_id for request in stream_requests], ["voice_assistant"] * 3)
        self.assertEqual([request.reset_hot_stage_ids for request in stream_requests], [True, False, False])

    def test_build_policy_family_baseline_core(self):
        module = load_module()

        policies = module.build_policy_family("baseline_core")

        self.assertEqual(
            [policy.policy_id for policy in policies],
            [
                "scheduler_support_cache_aware",
                "scheduler_support_cache_oblivious",
                "static_isolated_best",
            ],
        )

    def test_build_policy_family_mixed_sparse_search_omits_preload_variants(self):
        module = load_module()

        policies = module.build_policy_family("mixed_sparse_search")

        self.assertIn("scheduler_support_cache_aware", [policy.policy_id for policy in policies])
        self.assertIn("scheduler_support_cache_oblivious", [policy.policy_id for policy in policies])
        self.assertIn("static_isolated_best", [policy.policy_id for policy in policies])
        self.assertNotIn("scheduler_support_warmset_preload", [policy.policy_id for policy in policies])
        self.assertNotIn("scheduler_support_warmset_budgeted", [policy.policy_id for policy in policies])

    def test_build_policy_family_mixed_large_static_search_includes_large_statics(self):
        module = load_module()

        policies = module.build_policy_family("mixed_large_static_search")

        self.assertEqual(
            [policy.policy_id for policy in policies],
            [
                "scheduler_support_cache_aware",
                "scheduler_support_cache_oblivious",
                "static_isolated_best",
                "static_large_npu_mix",
                "static_large_cpu_mix",
            ],
        )

    def test_build_policy_family_gemma1b_large_voice_probe_is_focused(self):
        module = load_module()

        policies = module.build_policy_family("gemma1b_large_voice_probe")

        self.assertEqual(
            [policy.policy_id for policy in policies],
            [
                "scheduler_gemma1b_large_voice_only",
                "static_retained_voice",
                "static_large_gemma1b_npu",
                "static_large_gemma1b_cpu",
            ],
        )

    def test_build_policy_family_gemma1b_large_rag_probe_is_focused(self):
        module = load_module()

        policies = module.build_policy_family("gemma1b_large_rag_probe")

        self.assertEqual(
            [policy.policy_id for policy in policies],
            [
                "scheduler_gemma1b_large_rag_probe",
                "static_retained_rag",
                "static_large_gemma1b_rag",
            ],
        )

    def test_cli_rejects_unknown_stream_scenario(self):
        module = load_module()

        with self.assertRaises(SystemExit):
            module.parse_args(["--output-dir", "/tmp/out", "--scenario", "unknown-scenario"])

    def test_cli_accepts_named_policy_family(self):
        module = load_module()

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module,
            "evaluate_live_scheduler_stream",
            return_value={"status": "pass"},
        ) as eval_mock:
            rc = module.main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "stream_report"),
                    "--policy-family",
                    "gemma1b_large_voice_probe",
                    "--scenario",
                    "voice_repeat_hot",
                ]
            )

        self.assertEqual(rc, 0)
        self.assertEqual(
            [policy.policy_id for policy in eval_mock.call_args.kwargs["policies"]],
            [
                "scheduler_gemma1b_large_voice_only",
                "static_retained_voice",
                "static_large_gemma1b_npu",
                "static_large_gemma1b_cpu",
            ],
        )

    def test_vlm_reset_cold_scenario_requests_runtime_reset(self):
        module = load_module()

        requests = module.build_stream_requests("vlm_reset_cold")

        self.assertEqual(len(requests), 3)
        self.assertTrue(all(request.reset_hot_stage_ids for request in requests))
        self.assertTrue(
            all(
                request.metadata.get("runtime_reset_stage_ids") == ["fastvlm.cpu", "fastvlm.npu"]
                for request in requests
            )
        )

    def test_rag_reset_cold_scenario_requests_runtime_reset_for_all_rag_stages(self):
        module = load_module()

        requests = module.build_stream_requests("rag_reset_cold")

        self.assertEqual(len(requests), 3)
        self.assertTrue(all(request.reset_hot_stage_ids for request in requests))
        self.assertTrue(
            all(
                request.metadata.get("runtime_reset_stage_ids")
                == ["fastvlm.npu", "embeddinggemma.cpu", "gemma270.npu"]
                for request in requests
            )
        )

    def test_rag_repeat_hot_scenario_reuses_hot_state_after_first_request(self):
        module = load_module()

        requests = module.build_stream_requests("rag_repeat_hot")

        self.assertEqual([request.workload_id for request in requests], ["multimodal_rag"] * 3)
        self.assertEqual([request.reset_hot_stage_ids for request in requests], [True, False, False])


if __name__ == "__main__":
    unittest.main()
