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


class BuildCachePreloadBenchmarkInventoryTest(unittest.TestCase):
    def test_cli_writes_inventory_bundle(self):
        module = load_module("build_cache_preload_benchmark_inventory.py")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = pathlib.Path(tmpdir)
            cache_report = tmp / "cache.json"
            cache_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "status": "pass",
                            "baseline_cache_state": "nocache",
                            "baseline_latency_ms": 100.0,
                            "best_cache_state": "warm_cache",
                            "best_latency_ms": 50.0,
                            "best_speedup_vs_baseline": 2.0,
                            "warm_vs_cold_speedup": 1.25,
                        }
                    }
                ),
                encoding="utf-8",
            )
            preload_report = tmp / "preload.json"
            preload_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "mode": "smart_preload",
                            "workloads": {
                                "vlm_one_shot": {
                                    "first_request_latency_ms": 90.0,
                                    "followup_request_latency_ms": 80.0,
                                    "speedup_followup_vs_first": 1.125,
                                }
                            },
                        }
                    }
                ),
                encoding="utf-8",
            )
            output_dir = tmp / "out"
            rc = module.main(
                [
                    "--output-dir",
                    str(output_dir),
                    "--cache-report",
                    f"gemma270.cpu={cache_report}",
                    "--preload-report",
                    f"smart_preload={preload_report}",
                ]
            )
            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["cache_runs"][0]["stage_id"], "gemma270.cpu")
            self.assertEqual(payload["preload_modes"][0]["mode"], "smart_preload")
            csv_text = (output_dir / "cache_runs.csv").read_text(encoding="utf-8")
            self.assertIn("gemma270.cpu", csv_text)
            md_text = (output_dir / "report.md").read_text(encoding="utf-8")
            self.assertIn("Cache Benchmarks", md_text)


if __name__ == "__main__":
    unittest.main()
