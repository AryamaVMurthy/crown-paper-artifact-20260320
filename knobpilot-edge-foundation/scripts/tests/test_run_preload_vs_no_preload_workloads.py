import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "run_preload_vs_no_preload_workloads.py"
    spec = importlib.util.spec_from_file_location("run_preload_vs_no_preload_workloads", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunPreloadVsNoPreloadWorkloadsTest(unittest.TestCase):
    def test_cli_emits_report_for_preload_mode(self):
        module = load_module()
        fake_summary = {
            "mode": "smart_preload",
            "workloads": {
                "vlm_one_shot": {
                    "first_request_latency_ms": 5000.0,
                    "followup_request_latency_ms": 4800.0,
                    "speedup_followup_vs_first": 5000.0 / 4800.0,
                }
            },
        }
        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module, "run_comparison", return_value={"summary": fake_summary, "preload_rows": [], "rows": []}
        ):
            rc = module.main(["--mode", "smart_preload", "--output-dir", str(pathlib.Path(tmpdir) / "out")])
            self.assertEqual(rc, 0)
            payload = json.loads((pathlib.Path(tmpdir) / "out" / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["mode"], "smart_preload")


if __name__ == "__main__":
    unittest.main()
