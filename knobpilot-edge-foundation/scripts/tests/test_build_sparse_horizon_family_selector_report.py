import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "build_sparse_horizon_family_selector_report.py"
    spec = importlib.util.spec_from_file_location("build_sparse_horizon_family_selector_report", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildSparseHorizonFamilySelectorReportTest(unittest.TestCase):
    def test_build_summary_prefers_cache_aware_when_it_wins(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            report_dir_1 = tmpdir_path / "report-1"
            report_dir_2 = tmpdir_path / "report-2"
            report_dir_1.mkdir()
            report_dir_2.mkdir()
            (report_dir_1 / "report.json").write_text(
                json.dumps(
                    {
                        "policies": [
                            {"policy_id": "scheduler_support_cache_aware", "total_latency_ms": 100.0},
                            {"policy_id": "scheduler_support_warmset_preload", "total_latency_ms": 150.0},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            (report_dir_2 / "report.json").write_text(
                json.dumps(
                    {
                        "policies": [
                            {"policy_id": "scheduler_support_cache_aware", "total_latency_ms": 80.0},
                            {"policy_id": "scheduler_support_warmset_preload", "total_latency_ms": 120.0},
                        ]
                    }
                ),
                encoding="utf-8",
            )

            summary = module.build_summary(input_dirs=[report_dir_1, report_dir_2])

        self.assertEqual(summary["trace_count"], 2)
        self.assertEqual(summary["selected_policy_id"], "scheduler_support_cache_aware")
        self.assertEqual(summary["cache_aware_wins"], 2)
        self.assertEqual(summary["warmset_preload_wins"], 0)
        self.assertAlmostEqual(summary["aggregate_speedup_vs_warmset_preload"], 1.5)
        self.assertEqual(summary["aggregate_speedup_selected_vs_warmset_preload"], summary["aggregate_speedup_vs_warmset_preload"])
        self.assertEqual(summary["skipped_report_count"], 0)
        self.assertEqual(summary["exact_winner_match_rate"], 1.0)

    def test_build_summary_skips_reports_missing_required_policies(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            report_dir = tmpdir_path / "report"
            report_dir.mkdir()
            (report_dir / "report.json").write_text(
                json.dumps(
                    {
                        "policies": [
                            {"policy_id": "scheduler_support_cache_aware", "total_latency_ms": 100.0},
                        ]
                    }
                ),
                encoding="utf-8",
            )

            summary = module.build_summary(input_dirs=[report_dir])

        self.assertEqual(summary["trace_count"], 0)
        self.assertEqual(summary["skipped_report_count"], 1)

    def test_build_summary_skips_reports_with_non_positive_latencies(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            report_dir = tmpdir_path / "report"
            report_dir.mkdir()
            (report_dir / "report.json").write_text(
                json.dumps(
                    {
                        "policies": [
                            {"policy_id": "scheduler_support_cache_aware", "total_latency_ms": 0.0},
                            {"policy_id": "scheduler_support_warmset_preload", "total_latency_ms": 50.0},
                        ]
                    }
                ),
                encoding="utf-8",
            )

            summary = module.build_summary(input_dirs=[report_dir])

        self.assertEqual(summary["trace_count"], 0)
        self.assertEqual(summary["skipped_report_count"], 1)
        self.assertEqual(summary["skipped_reports"][0]["reason"], "non-positive policy latency in paired report")


if __name__ == "__main__":
    unittest.main()
