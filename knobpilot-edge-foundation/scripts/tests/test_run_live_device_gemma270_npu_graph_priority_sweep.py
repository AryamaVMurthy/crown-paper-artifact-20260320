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
        / "run_live_device_gemma270_npu_graph_priority_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_gemma270_npu_graph_priority_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceGemma270NpuGraphPrioritySweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_rows = [
            {
                "graph_priority": "default",
                "status": "pass",
                "latency_ms": 60.0,
                "response_text": "OK",
                "log_path": "/tmp/priority_default.log",
                "metadata": {},
            },
            {
                "graph_priority": "high",
                "status": "pass",
                "latency_ms": 58.0,
                "response_text": "OK",
                "log_path": "/tmp/priority_high.log",
                "metadata": {},
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "graph_priority_sweep"
            with mock.patch.object(module, "run_graph_priority_sweep", return_value=fake_rows):
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--graph-priorities",
                        "default,high",
                    ]
                )

            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_graph_priority"], "high")


if __name__ == "__main__":
    unittest.main()
