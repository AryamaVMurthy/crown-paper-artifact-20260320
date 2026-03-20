import importlib.util
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = (
        pathlib.Path(__file__).resolve().parents[1]
        / "model_cache_sweep_common.py"
    )
    spec = importlib.util.spec_from_file_location(
        "model_cache_sweep_common",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class ModelCacheSweepCommonTest(unittest.TestCase):
    def test_require_cache_marker_rejects_missing_build(self):
        module = load_module()
        with self.assertRaises(RuntimeError):
            module.require_cache_marker(
                result_metadata={"cache": {"cache_build_detected": False}},
                cache_state="cold_cache",
                require_build=True,
                require_load=False,
                log_path=pathlib.Path("/tmp/missing-build.log"),
            )

    def test_require_cache_marker_rejects_missing_load(self):
        module = load_module()
        with self.assertRaises(RuntimeError):
            module.require_cache_marker(
                result_metadata={"cache": {"cache_load_detected": False}},
                cache_state="warm_cache",
                require_build=False,
                require_load=True,
                log_path=pathlib.Path("/tmp/missing-load.log"),
            )

    def test_build_summary_requires_cold_and_warm_rows(self):
        module = load_module()
        with self.assertRaises(ValueError):
            module.build_cache_sweep_summary(
                [{"cache_state": "nocache", "status": "pass", "latency_ms": 100.0}],
                baseline_cache_state="nocache",
                sweep_name="Example Sweep",
            )

    def test_build_summary_reports_best_and_speedups(self):
        module = load_module()
        rows = [
            {"cache_state": "nocache", "status": "pass", "latency_ms": 100.0},
            {"cache_state": "cold_cache", "status": "pass", "latency_ms": 80.0},
            {"cache_state": "warm_cache", "status": "pass", "latency_ms": 50.0},
        ]
        summary = module.build_cache_sweep_summary(
            rows,
            baseline_cache_state="nocache",
            sweep_name="Example Sweep",
        )
        self.assertEqual(summary["best_cache_state"], "warm_cache")
        self.assertAlmostEqual(summary["best_speedup_vs_baseline"], 2.0)
        self.assertAlmostEqual(summary["warm_vs_cold_speedup"], 1.6)

    def test_write_report_emits_json_markdown_and_html(self):
        module = load_module()
        rows = [
            {
                "cache_state": "nocache",
                "status": "pass",
                "latency_ms": 100.0,
                "response_text": "OK",
                "log_path": "/tmp/nocache.log",
            },
            {
                "cache_state": "cold_cache",
                "status": "pass",
                "latency_ms": 80.0,
                "response_text": "OK",
                "log_path": "/tmp/cold.log",
            },
            {
                "cache_state": "warm_cache",
                "status": "pass",
                "latency_ms": 50.0,
                "response_text": "OK",
                "log_path": "/tmp/warm.log",
            },
        ]
        summary = module.build_cache_sweep_summary(
            rows,
            baseline_cache_state="nocache",
            sweep_name="Example Sweep",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            module.write_cache_sweep_report(
                output_dir=out,
                summary=summary,
                rows=rows,
                title="Example Sweep",
            )
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "report.md").is_file())
            self.assertTrue((out / "report.html").is_file())


if __name__ == "__main__":
    unittest.main()
