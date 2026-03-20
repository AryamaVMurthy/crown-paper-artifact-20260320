import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from dataclasses import replace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_scheduler_streams import StreamPolicy


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "run_preload_gate_sweep.py"
    spec = importlib.util.spec_from_file_location("run_preload_gate_sweep", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunPreloadGateSweepTest(unittest.TestCase):
    def test_sweep_picks_best_metadata_grid_point(self):
        module = load_module()
        report = {"policies": [{"policy_id": "scheduler_support_warmset_budgeted", "steps": []}]}
        configs = [
            {
                "preload_min_queue_depth": 1,
                "preload_min_thermal_headroom": 0.0,
                "preload_min_net_benefit_ms": 0.0,
                "preload_cost_threshold_ratio": 1.0,
                "preload_min_warm_value_ms": 0.0,
                "execute_preloads": True,
            },
            {
                "preload_min_queue_depth": 2,
                "preload_min_thermal_headroom": 0.55,
                "preload_min_net_benefit_ms": 1000.0,
                "preload_cost_threshold_ratio": 0.5,
                "preload_min_warm_value_ms": 500.0,
                "execute_preloads": True,
            },
        ]

        def fake_replay(*, report, policy, scheduler=None, output_dir=None):
            if policy.metadata["preload_min_queue_depth"] == 2:
                return {
                    "baseline_total_latency_ms": 100.0,
                    "counterfactual_total_latency_ms": 20.0,
                    "speedup_vs_baseline": 5.0,
                    "suppressed_preload_count": 1,
                }
            return {
                "baseline_total_latency_ms": 100.0,
                "counterfactual_total_latency_ms": 50.0,
                "speedup_vs_baseline": 2.0,
                "suppressed_preload_count": 0,
            }

        with mock.patch.object(
            module,
            "build_default_stream_policies",
            return_value=(
                replace(
                    StreamPolicy(
                        policy_id="scheduler_support_warmset_budgeted",
                        selection_mode="scheduler",
                        candidate_manifests={},
                        cache_aware=True,
                        metadata={},
                    ),
                    metadata={},
                ),
            ),
        ), mock.patch.object(module, "replay_preload_gate_from_report_policy", side_effect=fake_replay):
            summary = module.search_preload_gate_configs(
                source_reports=[report, report],
                policy_ids=["scheduler_support_warmset_budgeted", "scheduler_support_warmset_budgeted"],
                configs=configs,
            )

        self.assertEqual(summary["trace_count"], 2)
        self.assertEqual(summary["best"]["config"]["preload_min_queue_depth"], 2)
        self.assertEqual(summary["best"]["speedup_vs_baseline"], 5.0)

    def test_cli_writes_summary(self):
        module = load_module()
        report = {"policies": [{"policy_id": "scheduler_support_warmset_budgeted", "steps": []}]}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            report_path = tmpdir_path / "report.json"
            report_path.write_text(json.dumps(report), encoding="utf-8")
            output_dir = tmpdir_path / "out"
            with mock.patch.object(
                module,
                "replay_preload_gate_from_report_policy",
                return_value={
                    "baseline_total_latency_ms": 100.0,
                    "counterfactual_total_latency_ms": 20.0,
                    "speedup_vs_baseline": 5.0,
                    "suppressed_preload_count": 1,
                },
            ), mock.patch.object(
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
            ):
                rc = module.main(
                    [
                        "--source-report",
                        str(report_path),
                        "--policy-id",
                        "scheduler_support_warmset_budgeted",
                        "--output-dir",
                        str(output_dir),
                        "--queue-depth-values",
                        "1,2",
                        "--thermal-headroom-values",
                        "0.0,0.55",
                        "--net-benefit-values",
                        "0,1000",
                    ]
                )
            self.assertEqual(rc, 0)
            summary = json.loads((output_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["best"]["speedup_vs_baseline"], 5.0)
            self.assertTrue((output_dir / "report.md").is_file())

    def test_grouped_sweep_tunes_per_policy_id(self):
        module = load_module()
        report = {
            "policies": [
                {"policy_id": "scheduler_support_warmset_budgeted", "steps": []},
                {"policy_id": "scheduler_support_warmset_preload", "steps": []},
            ]
        }

        def fake_replay(*, report, policy, scheduler=None, output_dir=None):
            if policy.policy_id == "scheduler_support_warmset_budgeted":
                if policy.metadata["preload_min_queue_depth"] == 2:
                    return {
                        "baseline_total_latency_ms": 100.0,
                        "counterfactual_total_latency_ms": 10.0,
                        "speedup_vs_baseline": 10.0,
                        "suppressed_preload_count": 2,
                    }
                return {
                    "baseline_total_latency_ms": 100.0,
                    "counterfactual_total_latency_ms": 50.0,
                    "speedup_vs_baseline": 2.0,
                    "suppressed_preload_count": 0,
                }
            if policy.metadata["preload_min_queue_depth"] == 1:
                return {
                    "baseline_total_latency_ms": 200.0,
                    "counterfactual_total_latency_ms": 40.0,
                    "speedup_vs_baseline": 5.0,
                    "suppressed_preload_count": 3,
                }
            return {
                "baseline_total_latency_ms": 200.0,
                "counterfactual_total_latency_ms": 120.0,
                "speedup_vs_baseline": 1.666667,
                "suppressed_preload_count": 1,
            }

        with mock.patch.object(
            module,
            "build_default_stream_policies",
            return_value=(
                replace(
                    StreamPolicy(
                        policy_id="scheduler_support_warmset_budgeted",
                        selection_mode="scheduler",
                        candidate_manifests={},
                        cache_aware=True,
                        metadata={},
                    ),
                    metadata={},
                ),
                replace(
                    StreamPolicy(
                        policy_id="scheduler_support_warmset_preload",
                        selection_mode="scheduler",
                        candidate_manifests={},
                        cache_aware=True,
                        metadata={},
                    ),
                    metadata={},
                ),
            ),
        ), mock.patch.object(module, "replay_preload_gate_from_report_policy", side_effect=fake_replay):
            summary = module.search_preload_gate_configs_by_policy_id(
                source_reports=[report, report],
                policy_ids=["scheduler_support_warmset_budgeted", "scheduler_support_warmset_preload"],
                configs=[
                    {
                        "preload_min_queue_depth": 1,
                        "preload_min_thermal_headroom": 0.0,
                        "preload_min_net_benefit_ms": 0.0,
                        "preload_cost_threshold_ratio": 1.0,
                        "preload_min_warm_value_ms": 0.0,
                        "execute_preloads": True,
                    },
                    {
                        "preload_min_queue_depth": 2,
                        "preload_min_thermal_headroom": 0.55,
                        "preload_min_net_benefit_ms": 1000.0,
                        "preload_cost_threshold_ratio": 0.5,
                        "preload_min_warm_value_ms": 500.0,
                        "execute_preloads": True,
                    },
                ],
            )

        self.assertEqual(summary["trace_count"], 2)
        self.assertEqual(summary["policy_group_count"], 2)
        self.assertEqual(summary["best_by_policy_id"]["scheduler_support_warmset_budgeted"]["config"]["preload_min_queue_depth"], 2)
        self.assertEqual(summary["best_by_policy_id"]["scheduler_support_warmset_preload"]["config"]["preload_min_queue_depth"], 1)
        self.assertAlmostEqual(summary["best"]["speedup_vs_baseline"], 6.0)

    def test_cli_grouped_sweep_writes_summary(self):
        module = load_module()
        report = {"policies": [{"policy_id": "scheduler_support_warmset_budgeted", "steps": []}]}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            report_path = tmpdir_path / "report.json"
            report_path.write_text(json.dumps(report), encoding="utf-8")
            output_dir = tmpdir_path / "out"
            with mock.patch.object(
                module,
                "replay_preload_gate_from_report_policy",
                return_value={
                    "baseline_total_latency_ms": 100.0,
                    "counterfactual_total_latency_ms": 20.0,
                    "speedup_vs_baseline": 5.0,
                    "suppressed_preload_count": 1,
                },
            ), mock.patch.object(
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
            ):
                rc = module.main(
                    [
                        "--source-report",
                        str(report_path),
                        "--policy-id",
                        "scheduler_support_warmset_budgeted",
                        "--output-dir",
                        str(output_dir),
                        "--group-by-policy-id",
                        "--queue-depth-values",
                        "1,2",
                        "--thermal-headroom-values",
                        "0.0,0.55",
                        "--net-benefit-values",
                        "0,1000",
                    ]
                )
            self.assertEqual(rc, 0)
            summary = json.loads((output_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertIn("best_by_policy_id", summary)
            self.assertEqual(summary["best"]["speedup_vs_baseline"], 5.0)
            self.assertTrue((output_dir / "report.md").is_file())


if __name__ == "__main__":
    unittest.main()
