import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "run_npu_first_pipeline_variants.py"
    spec = importlib.util.spec_from_file_location(
        "run_npu_first_pipeline_variants",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunNpuFirstPipelineVariantsScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts_for_voice(self):
        module = load_module()
        fake_report = {
            "status": "pass",
            "summary": {
                "baseline_variant_id": "voice-default",
                "best_variant_id": "voice-vtcm-8mb",
                "best_speedup_vs_baseline": 1.03,
                "row_count": 2,
            },
            "rows": [
                {"variant_id": "voice-default", "status": "pass", "latency_ms": 660.0},
                {"variant_id": "voice-vtcm-8mb", "status": "pass", "latency_ms": 641.0},
            ],
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "voice_variants"
            with mock.patch.object(module, "run_variant_experiment", return_value=fake_report):
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--workload-id",
                        "voice_assistant",
                    ]
                )

            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_variant_id"], "voice-vtcm-8mb")


if __name__ == "__main__":
    unittest.main()
