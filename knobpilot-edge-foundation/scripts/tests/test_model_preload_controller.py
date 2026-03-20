import importlib.util
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module():
    module_path = pathlib.Path(__file__).resolve().parents[1] / "model_preload_controller.py"
    spec = importlib.util.spec_from_file_location("model_preload_controller", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class ModelPreloadControllerTest(unittest.TestCase):
    def test_preload_manifests_records_latency_and_status(self):
        module = load_module()

        class FakeResult:
            status = "pass"
            total_latency_ms = 123.0
            metadata = {"primary_latency_ms": 120.0}

        manifest = module.BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(module.StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module, "run_manifest_pipeline", return_value=FakeResult()
        ):
            rows = module.preload_manifests(
                manifests=[manifest],
                output_dir=pathlib.Path(tmpdir),
            )

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["manifest_id"], "vlm-one-shot-cpu-small")
        self.assertEqual(rows[0]["status"], "pass")
        self.assertEqual(rows[0]["total_latency_ms"], 123.0)

    def test_preload_manifests_raises_on_failure(self):
        module = load_module()

        class FakeResult:
            status = "fail"
            total_latency_ms = 123.0
            metadata = {}

        manifest = module.BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(module.StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module, "run_manifest_pipeline", return_value=FakeResult()
        ):
            with self.assertRaises(RuntimeError):
                module.preload_manifests(
                    manifests=[manifest],
                    output_dir=pathlib.Path(tmpdir),
                )


if __name__ == "__main__":
    unittest.main()
