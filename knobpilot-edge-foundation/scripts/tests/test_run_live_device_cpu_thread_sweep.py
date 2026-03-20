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
        / "run_live_device_cpu_thread_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_cpu_thread_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceCpuThreadSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_rows = [
            {
                "stage_id": "gemma270.cpu",
                "thread_count": 1,
                "status": "pass",
                "latency_ms": 1200.0,
                "response_text": "OK",
                "log_path": "/tmp/t1.log",
            },
            {
                "stage_id": "gemma270.cpu",
                "thread_count": 4,
                "status": "pass",
                "latency_ms": 700.0,
                "response_text": "OK",
                "log_path": "/tmp/t4.log",
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "cpu_thread_sweep"
            with mock.patch.object(
                module,
                "run_cpu_thread_sweep",
                return_value=fake_rows,
            ):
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
