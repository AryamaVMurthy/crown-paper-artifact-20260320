import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "build_gemma1b_knob_inventory.py"
    spec = importlib.util.spec_from_file_location("build_gemma1b_knob_inventory", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildGemma1BKnobInventoryTest(unittest.TestCase):
    def test_build_inventory_writes_bundle(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            for category, relative_path, knob_name in module.REPORT_SPECS:
                report_path = root / relative_path
                report_path.parent.mkdir(parents=True, exist_ok=True)
                payload = {
                    "summary": {
                        "status": "pass",
                        "best_speedup_vs_baseline": 1.25,
                        "best_latency_ms": 40.0,
                    },
                    "rows": [
                        {
                            knob_name: "x",
                            "status": "pass",
                            "latency_ms": 40.0,
                        }
                    ],
                }
                report_path.write_text(json.dumps(payload), encoding="utf-8")
            output_dir = root / "inventory"
            payload = module.build_inventory(repo_root=root, output_dir=output_dir)
            self.assertEqual(len(payload["summary"]), len(module.REPORT_SPECS))
            self.assertTrue((output_dir / "report.md").is_file())
            self.assertTrue((output_dir / "summary.csv").is_file())


if __name__ == "__main__":
    unittest.main()
