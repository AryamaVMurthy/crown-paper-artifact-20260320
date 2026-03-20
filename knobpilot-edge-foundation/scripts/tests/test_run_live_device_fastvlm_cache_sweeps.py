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


class RunLiveDeviceFastVlmCacheSweepScriptTest(unittest.TestCase):
    def test_cpu_cli_emits_expected_artifacts(self):
        module = load_module("run_live_device_fastvlm_cpu_cache_sweep.py")
        fake_rows = [
            {
                "cache_state": "nocache",
                "status": "pass",
                "latency_ms": 5400.0,
                "response_text": "caption",
                "log_path": "/tmp/fastvlm_cpu_nocache.log",
                "metadata": {"cache": {"cache_dir": ":nocache"}},
            },
            {
                "cache_state": "cold_cache",
                "status": "pass",
                "latency_ms": 5000.0,
                "response_text": "caption",
                "log_path": "/tmp/fastvlm_cpu_cold.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
            {
                "cache_state": "warm_cache",
                "status": "pass",
                "latency_ms": 4700.0,
                "response_text": "caption",
                "log_path": "/tmp/fastvlm_cpu_warm.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "fastvlm_cpu_cache"
            with mock.patch.object(module, "run_cpu_cache_sweep", return_value=fake_rows):
                rc = module.main(["--output-dir", str(output_dir)])
            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_cache_state"], "warm_cache")
            self.assertAlmostEqual(payload["summary"]["warm_vs_cold_speedup"], 5000.0 / 4700.0)

    def test_npu_cli_emits_expected_artifacts(self):
        module = load_module("run_live_device_fastvlm_npu_cache_sweep.py")
        fake_rows = [
            {
                "cache_state": "nocache",
                "status": "pass",
                "latency_ms": 5900.0,
                "response_text": "caption",
                "log_path": "/tmp/fastvlm_npu_nocache.log",
                "metadata": {"cache": {"cache_dir": ":nocache"}},
            },
            {
                "cache_state": "cold_cache",
                "status": "pass",
                "latency_ms": 5750.0,
                "response_text": "caption",
                "log_path": "/tmp/fastvlm_npu_cold.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
            {
                "cache_state": "warm_cache",
                "status": "pass",
                "latency_ms": 5600.0,
                "response_text": "caption",
                "log_path": "/tmp/fastvlm_npu_warm.log",
                "metadata": {"cache": {"cache_dir": "/tmp/cache"}},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "fastvlm_npu_cache"
            with mock.patch.object(module, "run_npu_cache_sweep", return_value=fake_rows):
                rc = module.main(["--output-dir", str(output_dir)])
            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_cache_state"], "warm_cache")
            self.assertAlmostEqual(payload["summary"]["best_speedup_vs_baseline"], 5900.0 / 5600.0)

    def test_npu_sweep_preserves_marker_failures_in_rows(self):
        module = load_module("run_live_device_fastvlm_npu_cache_sweep.py")
        fake_result = mock.Mock(
            status="pass",
            latency_ms=5600.0,
            response_text="caption",
            log_path="/tmp/fastvlm_npu.log",
            metadata={"cache": {"cache_dir": "/tmp/cache"}},
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "fastvlm_npu_cache"
            with (
                mock.patch.object(module, "_adb_reset_dir"),
                mock.patch.object(module, "_run_fastvlm_npu", return_value=fake_result),
                mock.patch.object(module, "require_cache_marker", side_effect=RuntimeError("missing marker")),
            ):
                rows = module.run_npu_cache_sweep(output_dir=output_dir)

        self.assertEqual([row["cache_state"] for row in rows], ["nocache", "cold_cache", "warm_cache"])
        self.assertEqual(rows[0]["status"], "pass")
        self.assertEqual(rows[1]["status"], "fail")
        self.assertEqual(rows[1]["failure_reason"], "missing marker")
        self.assertEqual(rows[2]["status"], "fail")
        self.assertEqual(rows[2]["failure_reason"], "missing marker")


if __name__ == "__main__":
    unittest.main()
