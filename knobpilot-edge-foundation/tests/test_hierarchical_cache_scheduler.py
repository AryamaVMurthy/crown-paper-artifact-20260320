import importlib.util
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_module():
    module_path = REPO_ROOT / "scheduler" / "hierarchical_cache_scheduler.py"
    spec = importlib.util.spec_from_file_location("hierarchical_cache_scheduler", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class HierarchicalCacheSchedulerTest(unittest.TestCase):
    def test_routes_repeated_gemma_service_to_resident_window_scheduler(self):
        module = load_module()
        scheduler = module.HierarchicalCacheScheduler.from_repo_root(repo_root=REPO_ROOT, min_resident_window_speedup=1.1)

        decision = scheduler.choose(
            module.HierarchicalSchedulingRequest(
                workflow_kind="repeated_service_window",
                request_count=8,
                repeated_stage_id="gemma1b.cpu",
                num_cpu_threads=8,
            )
        )

        self.assertEqual(decision.scheduler_kind, "resident_window")
        self.assertEqual(decision.recommended_policy, "cold_then_warm")
        self.assertGreater(decision.predicted_speedup_vs_baseline, 10.0)

    def test_falls_back_to_mixed_scheduler_for_non_qualifying_stage(self):
        module = load_module()
        scheduler = module.HierarchicalCacheScheduler.from_repo_root(repo_root=REPO_ROOT, min_resident_window_speedup=1.5)

        decision = scheduler.choose(
            module.HierarchicalSchedulingRequest(
                workflow_kind="repeated_service_window",
                request_count=8,
                repeated_stage_id="fastvlm.cpu",
                num_cpu_threads=8,
            )
        )

        self.assertEqual(decision.scheduler_kind, "mixed_manifest")
        self.assertEqual(decision.recommended_policy, "scheduler_support_cache_aware")

    def test_routes_secondary_gemma270_service_window_when_threshold_allows(self):
        module = load_module()
        scheduler = module.HierarchicalCacheScheduler.from_repo_root(repo_root=REPO_ROOT, min_resident_window_speedup=1.5)

        decision = scheduler.choose(
            module.HierarchicalSchedulingRequest(
                workflow_kind="repeated_service_window",
                request_count=16,
                repeated_stage_id="gemma270.cpu",
                num_cpu_threads=8,
            )
        )

        self.assertEqual(decision.scheduler_kind, "resident_window")
        self.assertEqual(decision.recommended_policy, "cold_then_warm")
        self.assertGreater(decision.predicted_speedup_vs_baseline, 1.8)


if __name__ == "__main__":
    unittest.main()
