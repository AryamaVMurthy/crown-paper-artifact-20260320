import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module(script_name: str):
    module_path = pathlib.Path(__file__).resolve().parents[1] / script_name
    spec = importlib.util.spec_from_file_location(script_name.replace(".py", ""), module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceGemma1BCacheSweepScriptTest(unittest.TestCase):
    def test_cpu_cli_emits_expected_artifacts(self):
        module = load_module("run_live_device_gemma1b_cpu_cache_sweep.py")
        fake_rows = [
            {
                "cache_state": "nocache",
                "status": "pass",
                "latency_ms": 1800.0,
                "response_text": "OK",
                "log_path": "/tmp/gemma1b_cpu_nocache.log",
                "metadata": {"cache": {"cache_dir": ":nocache"}},
            },
            {
                "cache_state": "cold_cache",
                "status": "pass",
                "latency_ms": 1350.0,
                "response_text": "OK",
                "log_path": "/tmp/gemma1b_cpu_cold.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
            {
                "cache_state": "warm_cache",
                "status": "pass",
                "latency_ms": 1100.0,
                "response_text": "OK",
                "log_path": "/tmp/gemma1b_cpu_warm.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "gemma1b_cpu_cache"
            with mock.patch.object(module, "run_cpu_cache_sweep", return_value=fake_rows):
                rc = module.main(["--output-dir", str(output_dir)])
            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_cache_state"], "warm_cache")
            self.assertAlmostEqual(payload["summary"]["best_speedup_vs_baseline"], 1800.0 / 1100.0)

    def test_npu_cli_emits_expected_artifacts(self):
        module = load_module("run_live_device_gemma1b_npu_cache_sweep.py")
        fake_rows = [
            {
                "cache_state": "nocache",
                "status": "pass",
                "latency_ms": 85.0,
                "response_text": "OK",
                "log_path": "/tmp/gemma1b_npu_nocache.log",
                "metadata": {"cache": {"cache_dir": ":nocache"}},
            },
            {
                "cache_state": "cold_cache",
                "status": "pass",
                "latency_ms": 79.0,
                "response_text": "OK",
                "log_path": "/tmp/gemma1b_npu_cold.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
            {
                "cache_state": "warm_cache",
                "status": "pass",
                "latency_ms": 78.5,
                "response_text": "OK",
                "log_path": "/tmp/gemma1b_npu_warm.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "gemma1b_npu_cache"
            with mock.patch.object(module, "run_npu_cache_sweep", return_value=fake_rows):
                rc = module.main(["--output-dir", str(output_dir)])
            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_cache_state"], "warm_cache")
            self.assertAlmostEqual(payload["summary"]["warm_vs_cold_speedup"], 79.0 / 78.5)


if __name__ == "__main__":
    unittest.main()
