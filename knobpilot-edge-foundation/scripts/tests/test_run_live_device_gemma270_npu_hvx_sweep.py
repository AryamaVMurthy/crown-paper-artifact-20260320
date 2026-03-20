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
        / "run_live_device_gemma270_npu_hvx_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_gemma270_npu_hvx_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceGemma270NpuHvxSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_rows = [
            {
                "num_hvx_threads": 0,
                "status": "pass",
                "latency_ms": 60.0,
                "response_text": "OK",
                "log_path": "/tmp/hvx_0.log",
                "metadata": {},
            },
            {
                "num_hvx_threads": 2,
                "status": "pass",
                "latency_ms": 48.0,
                "response_text": "OK",
                "log_path": "/tmp/hvx_2.log",
                "metadata": {},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "hvx_sweep"
            with mock.patch.object(module, "run_hvx_thread_sweep", return_value=fake_rows):
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--num-hvx-threads",
                        "0,2",
                    ]
                )

            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_num_hvx_threads"], 2)


if __name__ == "__main__":
    unittest.main()
