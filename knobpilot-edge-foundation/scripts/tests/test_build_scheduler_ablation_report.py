import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_scheduler_ablation_report import build_report, write_report


def _policy(policy_id: str, mean_latency: float, *, stable: bool = True) -> dict[str, object]:
    return {
        "policy_id": policy_id,
        "repeat_count": 3,
        "pass_rate": 1.0,
        "total_latency_ms": {"min": mean_latency - 10.0, "mean": mean_latency, "max": mean_latency + 10.0},
        "steps": [
            {
                "stable_selected_manifest": stable,
            }
        ],
    }


class SchedulerAblationReportTest(unittest.TestCase):
    def test_build_report_summarizes_retained_holdouts(self):
        report = build_report(
            default_holdout_report={
                "policies": [
                    _policy("scheduler_support_cache_aware", 28521.1),
                    _policy("scheduler_support_warmset_budgeted", 28555.2),
                    _policy("scheduler_support_warmset_preload", 37729.6),
                ]
            },
            voice_holdout_report={
                "policies": [
                    _policy("scheduler_support_cache_aware", 3894.5),
                    _policy("scheduler_support_warmset_budgeted", 3873.2),
                    _policy("scheduler_support_warmset_preload", 12746.5),
                ]
            },
        )

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["summary"]["scenario_count"], 2)
        voice_best = next(row for row in report["summary"]["summary_by_scenario"] if row["scenario_id"] == "voice_repeat_hot")
        self.assertEqual(voice_best["winning_policy_id"], "scheduler_support_warmset_budgeted")
        mixed_preload = next(
            row
            for row in report["rows"]
            if row["scenario_id"] == "mixed_default" and row["policy_id"] == "scheduler_support_warmset_preload"
        )
        self.assertLess(float(mixed_preload["speedup_vs_cache_aware"]), 1.0)

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "scenario_id": "mixed_default",
                    "policy_id": "scheduler_support_cache_aware",
                    "repeat_count": 3,
                    "pass_rate": 1.0,
                    "all_step_manifests_stable": True,
                    "mean_total_latency_ms": 28521.1,
                    "latency_spread_ms": 24.9,
                    "speedup_vs_cache_aware": 1.0,
                }
            ],
            "summary": {
                "scenario_count": 1,
                "summary_by_scenario": [
                    {
                        "scenario_id": "mixed_default",
                        "winning_policy_id": "scheduler_support_cache_aware",
                        "winning_mean_latency_ms": 28521.1,
                        "policy_count": 1,
                    }
                ],
            },
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "rows.csv").is_file())
            self.assertTrue((out / "report.md").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["scenario_count"], 1)


if __name__ == "__main__":
    unittest.main()
