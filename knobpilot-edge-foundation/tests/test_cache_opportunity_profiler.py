import importlib.util
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_module():
    module_path = REPO_ROOT / "scheduler" / "cache_opportunity_profiler.py"
    spec = importlib.util.spec_from_file_location("cache_opportunity_profiler", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class CacheOpportunityProfilerTest(unittest.TestCase):
    def test_load_profile_exposes_gemma_service_window_and_first_order_knobs(self):
        module = load_module()
        profile = module.load_cache_opportunity_profile(repo_root=REPO_ROOT)

        best_window = profile.best_service_window_for_stage("gemma1b.cpu")
        self.assertIsNotNone(best_window)
        assert best_window is not None
        self.assertEqual(best_window.best_request_count, 64)
        self.assertEqual(best_window.best_num_cpu_threads, 8)
        self.assertGreater(best_window.best_speedup_vs_nocache, 16.0)

        gemma270_window = profile.best_service_window_for_stage("gemma270.cpu")
        self.assertIsNotNone(gemma270_window)
        assert gemma270_window is not None
        self.assertEqual(gemma270_window.best_request_count, 16)
        self.assertEqual(gemma270_window.best_num_cpu_threads, 8)
        self.assertGreater(gemma270_window.best_speedup_vs_nocache, 1.8)

        fastvlm_window = profile.best_service_window_for_stage("fastvlm.cpu")
        self.assertIsNotNone(fastvlm_window)
        assert fastvlm_window is not None
        self.assertEqual(fastvlm_window.best_request_count, 8)
        self.assertGreater(fastvlm_window.best_speedup_vs_nocache, 1.4)

        stage_ids = {(row.category, row.stage_id) for row in profile.stage_opportunities}
        self.assertIn(("cpu_cache", "gemma1b.cpu"), stage_ids)
        self.assertIn(("cpu_threads", "gemma1b.cpu"), stage_ids)
        self.assertIn(("npu_vtcm", "gemma1b.npu"), stage_ids)
        self.assertIn(("cpu_cache", "gemma270.cpu"), stage_ids)
        self.assertIn(("cpu_threads", "gemma270.cpu"), stage_ids)
        self.assertIn(("cpu_cache", "fastvlm.cpu"), stage_ids)


if __name__ == "__main__":
    unittest.main()
