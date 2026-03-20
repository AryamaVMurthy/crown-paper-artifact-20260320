import importlib.util
import pathlib
import sys
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


def load_module():
    module_path = REPO_ROOT / "scripts" / "build_policy_parameterization_report.py"
    spec = importlib.util.spec_from_file_location("build_policy_parameterization_report", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildPolicyParameterizationReportTest(unittest.TestCase):
    def test_build_summary_exposes_exact_runtime_terms(self):
        module = load_module()

        summary = module.build_summary(repo_root=REPO_ROOT, planner_overhead_rounds=3)

        self.assertEqual(summary["status"], "pass")
        self.assertEqual(summary["calibration"]["sample_count"], 18)
        self.assertEqual(summary["sparse_profile_gate"]["full_profile_family_count"], 21)
        self.assertEqual(summary["sparse_profile_gate"]["sparse_profile_family_count"], 3)
        self.assertEqual(summary["sparse_profile_gate"]["exact_winner_match_rate"], 1.0)
        self.assertEqual(
            summary["planner_objective"]["formula"],
            "objective_ms = base_total_latency_ms - profile_benefit_ms - future_cache_benefit_ms + memory_pressure_cost_ms",
        )
        self.assertIn("queue_pressure_cost_ms = max(0, queue_depth - 1) * 5.0", summary["resident_decision"]["rules"])
        self.assertIn("thermal_pressure_cost_ms = max(0, 1 - thermal_headroom) * 40.0", summary["resident_decision"]["rules"])
        self.assertEqual(summary["preload_gate"]["defaults"]["preload_min_queue_depth"], 0)
        self.assertEqual(summary["preload_gate"]["hard_gate"]["high_queue_low_thermal"], "queue_depth >= 3 and thermal_headroom < 0.55")
        self.assertEqual(summary["planner_overhead"]["overall"]["workload_count"], 3)
        self.assertGreater(summary["planner_overhead"]["overall"]["p50_ms"], 0.0)
        self.assertIn("voice_assistant", summary["planner_overhead"]["by_workload"])
        self.assertIn(("voice_assistant", "cold_cache"), {
            tuple(row["key"]) for row in summary["phase_ownership_bank"]["headline_rows"]
        })


if __name__ == "__main__":
    unittest.main()
