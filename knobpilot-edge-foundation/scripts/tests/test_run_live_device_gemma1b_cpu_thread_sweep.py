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
        / "run_live_device_gemma1b_cpu_thread_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_gemma1b_cpu_thread_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceGemma1BCpuThreadSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_rows = [
            {
                "stage_id": "gemma1b.cpu",
                "thread_count": 1,
                "status": "pass",
                "latency_ms": 100.0,
                "response_text": "OK",
                "log_path": "/tmp/cpu_1.log",
                "metadata": {},
            },
            {
                "stage_id": "gemma1b.cpu",
                "thread_count": 4,
                "status": "pass",
                "latency_ms": 60.0,
                "response_text": "OK",
                "log_path": "/tmp/cpu_4.log",
                "metadata": {},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "cpu_thread_sweep"
            with mock.patch.object(module, "run_cpu_thread_sweep", return_value=fake_rows):
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--thread-counts",
                        "1,4",
                    ]
                )

            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_thread_count"], 4)


if __name__ == "__main__":
    unittest.main()
