import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module(script_name: str):
    module_path = pathlib.Path(__file__).resolve().parents[1] / script_name
    spec = importlib.util.spec_from_file_location(script_name.replace(".py", ""), module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildMasterBenchmarkCatalogTest(unittest.TestCase):
    def test_cli_scans_report_tree_and_writes_catalog(self):
        module = load_module("build_master_benchmark_catalog.py")
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            report_a = root / "docs" / "reports" / "gemma270_cpu_cache_sweep_20260316"
            report_a.mkdir(parents=True)
            (report_a / "report.json").write_text(
                json.dumps({"summary": {"status": "pass", "best_speedup_vs_baseline": 2.0}}),
                encoding="utf-8",
            )
            report_b = root / "docs" / "reports" / "knobpilot_end_to_end_live_20260316_refresh"
            report_b.mkdir(parents=True)
            (report_b / "status.md").write_text(
                "# Status\n\n- acceptance status: `pass`\n- live device status: `pass`\n",
                encoding="utf-8",
            )
            output_dir = root / "out"
            rc = module.main(
                [
                    "--reports-root",
                    str(root / "docs" / "reports"),
                    "--output-dir",
                    str(output_dir),
                ]
            )
            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["report_count"], 2)
            self.assertIn("cache_sweep", payload["families"])
            self.assertIn("end_to_end_status", payload["families"])
            md = (output_dir / "report.md").read_text(encoding="utf-8")
            self.assertIn("Master Benchmark Catalog", md)

    def test_catalog_finds_nested_report_files(self):
        module = load_module("build_master_benchmark_catalog.py")
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            container = root / "docs" / "reports" / "preload_vs_no_preload_20260317"
            nested = container / "smart_preload"
            nested.mkdir(parents=True)
            (nested / "report.json").write_text(
                json.dumps({"summary": {"mode": "smart_preload"}}),
                encoding="utf-8",
            )
            payload = module.build_catalog(root / "docs" / "reports")
            entry = next(item for item in payload["entries"] if item["report_id"] == "preload_vs_no_preload_20260317")
            self.assertEqual(entry["source"], "nested")
            self.assertEqual(entry["asset_count"], 1)
            self.assertEqual(entry["nested_assets"][0]["relative_path"], "smart_preload/report.json")

    def test_catalog_recognizes_measured_bundle_summary_files(self):
        module = load_module("build_master_benchmark_catalog.py")
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            report_dir = root / "docs" / "reports" / "knobpilot_measured_bundle_20260316"
            report_dir.mkdir(parents=True)
            (report_dir / "acceptance_report.json").write_text(
                json.dumps({"overall_status": "pass", "pass_count": 15}),
                encoding="utf-8",
            )
            (report_dir / "simulator_verification.json").write_text(
                json.dumps({"latency_mape": 4.0}),
                encoding="utf-8",
            )
            payload = module.build_catalog(root / "docs" / "reports")
            entry = next(item for item in payload["entries"] if item["report_id"] == "knobpilot_measured_bundle_20260316")
            self.assertEqual(entry["source"], "nested")
            self.assertEqual(entry["asset_count"], 2)


if __name__ == "__main__":
    unittest.main()
