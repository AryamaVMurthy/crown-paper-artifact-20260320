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
        / "run_live_device_gemma270_npu_vtcm_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_gemma270_npu_vtcm_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceGemma270NpuVtcmSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_rows = [
            {
                "vtcm_size_mb": 0,
                "status": "pass",
                "latency_ms": 60.0,
                "response_text": "OK",
                "log_path": "/tmp/vtcm_0.log",
                "metadata": {},
            },
            {
                "vtcm_size_mb": 4,
                "status": "pass",
                "latency_ms": 48.0,
                "response_text": "OK",
                "log_path": "/tmp/vtcm_4.log",
                "metadata": {},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "vtcm_sweep"
            with mock.patch.object(module, "run_vtcm_size_sweep", return_value=fake_rows):
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--vtcm-sizes-mb",
                        "0,4",
                    ]
                )

            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_vtcm_size_mb"], 4)


if __name__ == "__main__":
    unittest.main()
