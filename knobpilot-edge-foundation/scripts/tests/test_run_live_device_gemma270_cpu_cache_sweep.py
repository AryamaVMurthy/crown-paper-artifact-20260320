import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module():
    module_path = (
        pathlib.Path(__file__).resolve().parents[1]
        / "run_live_device_gemma270_cpu_cache_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_gemma270_cpu_cache_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceGemma270CpuCacheSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_rows = [
            {
                "cache_state": "nocache",
                "status": "pass",
                "latency_ms": 900.0,
                "response_text": "OK",
                "log_path": "/tmp/cpu_nocache.log",
                "metadata": {"cache": {"cache_dir": ":nocache"}},
            },
            {
                "cache_state": "cold_cache",
                "status": "pass",
                "latency_ms": 820.0,
                "response_text": "OK",
                "log_path": "/tmp/cpu_cold.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
            {
                "cache_state": "warm_cache",
                "status": "pass",
                "latency_ms": 700.0,
                "response_text": "OK",
                "log_path": "/tmp/cpu_warm.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "cpu_cache_sweep"
            with mock.patch.object(module, "run_cpu_cache_sweep", return_value=fake_rows):
                rc = module.main(["--output-dir", str(output_dir)])

            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_cache_state"], "warm_cache")
            self.assertAlmostEqual(payload["summary"]["warm_vs_cold_speedup"], 820.0 / 700.0)


if __name__ == "__main__":
    unittest.main()
