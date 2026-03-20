import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "build_preload_gate_replay_summary.py"
    spec = importlib.util.spec_from_file_location("build_preload_gate_replay_summary", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildPreloadGateReplaySummaryTest(unittest.TestCase):
    def test_cli_aggregates_multiple_replay_reports(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            replay1 = tmpdir_path / "replay1"
            replay2 = tmpdir_path / "replay2"
            replay1.mkdir()
            replay2.mkdir()
            (replay1 / "report.json").write_text(
                json.dumps(
                    {
                        "source_report_policy_total_latency_ms": 12652.533,
                        "baseline_total_latency_ms": 12652.533,
                        "counterfactual_total_latency_ms": 3900.579,
                        "speedup_vs_baseline": 3.243758,
                        "policy_id": "scheduler_support_warmset_budgeted",
                        "suppressed_preload_count": 1,
                    }
                ),
                encoding="utf-8",
            )
            (replay2 / "report.json").write_text(
                json.dumps(
                    {
                        "source_report_policy_total_latency_ms": 37798.04,
                        "baseline_total_latency_ms": 37798.04,
                        "counterfactual_total_latency_ms": 28566.585642,
                        "speedup_vs_baseline": 1.323156,
                        "policy_id": "scheduler_support_warmset_preload",
                        "suppressed_preload_count": 2,
                    }
                ),
                encoding="utf-8",
            )
            output_dir = tmpdir_path / "summary"
            rc = module.main(
                [
                    "--input-dir",
                    str(replay1),
                    "--input-dir",
                    str(replay2),
                    "--output-dir",
                    str(output_dir),
                ]
            )
            self.assertEqual(rc, 0)
            summary = json.loads((output_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["trace_count"], 2)
            self.assertAlmostEqual(summary["total_baseline_latency_ms"], 50450.573)
            self.assertAlmostEqual(summary["total_counterfactual_latency_ms"], 32467.164642)
            self.assertAlmostEqual(summary["speedup_vs_baseline"], 1.553895)
            report_text = (output_dir / "report.md").read_text(encoding="utf-8")
            self.assertIn("scheduler_support_warmset_budgeted", report_text)
            self.assertIn("scheduler_support_warmset_preload", report_text)


if __name__ == "__main__":
    unittest.main()
