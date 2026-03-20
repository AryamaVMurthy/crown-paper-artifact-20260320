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
        / "run_live_device_gemma270_npu_combo_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_gemma270_npu_combo_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceGemma270NpuComboSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_rows = [
            {
                "mode": "burst",
                "vtcm_size_mb": 0,
                "status": "pass",
                "latency_ms": 52.74,
                "response_text": "OK",
                "log_path": "/tmp/burst_0.log",
                "metadata": {},
            },
            {
                "mode": "burst",
                "vtcm_size_mb": 8,
                "status": "pass",
                "latency_ms": 47.0,
                "response_text": "OK",
                "log_path": "/tmp/burst_8.log",
                "metadata": {},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "combo_sweep"
            with mock.patch.object(module, "run_combo_sweep", return_value=fake_rows):
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--modes",
                        "burst",
                        "--baseline-mode",
                        "burst",
                        "--vtcm-sizes-mb",
                        "0,8",
                    ]
                )

            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_mode"], "burst")
            self.assertEqual(payload["summary"]["best_vtcm_size_mb"], 8)


if __name__ == "__main__":
    unittest.main()
