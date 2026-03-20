import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "run_bounded_cache_scheduler_search.py"
    spec = importlib.util.spec_from_file_location("run_bounded_cache_scheduler_search", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunBoundedCacheSchedulerSearchTest(unittest.TestCase):
    def test_cli_routes_search_through_rotating_isolated_holdout(self):
        module = load_module()
        fake_report = {
            "status": "pass",
            "repeat_count": 3,
            "pass_count": 3,
            "fail_count": 0,
            "policy_count": 2,
            "runs": [],
            "policies": [
                {
                    "policy_id": "scheduler_support_cache_aware",
                    "pass_rate": 1.0,
                    "total_latency_ms": {"mean": 90.0, "min": 89.0, "max": 91.0},
                },
                {
                    "policy_id": "static_isolated_best",
                    "pass_rate": 1.0,
                    "total_latency_ms": {"mean": 100.0, "min": 99.0, "max": 101.0},
                },
            ],
        }

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module,
            "run_rotating_isolated_live_scheduler_stream_holdout",
            return_value=fake_report,
        ) as holdout_mock, mock.patch.object(
            module,
            "_build_scheduler",
            return_value=mock.Mock(),
        ):
            rc = module.main(
                [
                    "--scenario",
                    "mixed_default",
                    "--family",
                    "baseline_core",
                    "--repeat-count",
                    "3",
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "search"),
                ]
            )

            self.assertEqual(rc, 0)
            holdout_mock.assert_called_once()
            kwargs = holdout_mock.call_args.kwargs
            self.assertEqual(kwargs["repeat_count"], 3)
            self.assertEqual(len(kwargs["stream_requests"]), 4)
            self.assertEqual(
                [policy.policy_id for policy in kwargs["policies"]],
                [
                    "scheduler_support_cache_aware",
                    "scheduler_support_cache_oblivious",
                    "static_isolated_best",
                ],
            )

            summary_path = pathlib.Path(tmpdir) / "search" / "summary.json"
            self.assertTrue(summary_path.is_file())
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["scenario"], "mixed_default")
            self.assertEqual(summary["family"], "baseline_core")
            self.assertEqual(summary["best_policy_id"], "scheduler_support_cache_aware")
            self.assertEqual(summary["strongest_baseline_policy_id"], "static_isolated_best")
            self.assertAlmostEqual(summary["speedup_vs_strongest_baseline"], 100.0 / 90.0)

    def test_cli_rejects_unknown_family(self):
        module = load_module()
        with self.assertRaises(SystemExit):
            module.parse_args(
                [
                    "--scenario",
                    "mixed_default",
                    "--family",
                    "unknown",
                    "--output-dir",
                    "/tmp/search",
                ]
            )

    def test_cli_accepts_mixed_large_static_search_family(self):
        module = load_module()
        args = module.parse_args(
            [
                "--scenario",
                "mixed_default",
                "--family",
                "mixed_large_static_search",
                "--output-dir",
                "/tmp/search",
            ]
        )
        self.assertEqual(args.family, "mixed_large_static_search")

    def test_summary_ignores_failed_baseline_with_missing_latency(self):
        module = load_module()
        summary = module.build_summary(
            scenario="mixed_default",
            family="mixed_sparse_search",
            holdout_report={
                "repeat_count": 3,
                "pass_count": 3,
                "fail_count": 0,
                "policies": [
                    {
                        "policy_id": "scheduler_support_cache_aware",
                        "pass_rate": 1.0,
                        "total_latency_ms": {"mean": 100.0, "min": 99.0, "max": 101.0},
                    },
                    {
                        "policy_id": "scheduler_support_oblivious",
                        "pass_rate": 0.0,
                        "total_latency_ms": None,
                    },
                    {
                        "policy_id": "static_isolated_best",
                        "pass_rate": 1.0,
                        "total_latency_ms": {"mean": 110.0, "min": 109.0, "max": 111.0},
                    },
                ],
            },
        )
        self.assertEqual(summary["strongest_baseline_policy_id"], "static_isolated_best")
        self.assertAlmostEqual(summary["speedup_vs_strongest_baseline"], 1.1)
