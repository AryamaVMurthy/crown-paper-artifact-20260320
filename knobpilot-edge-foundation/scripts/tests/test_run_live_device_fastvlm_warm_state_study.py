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
        / "run_live_device_fastvlm_warm_state_study.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_fastvlm_warm_state_study",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceFastVlmWarmStateStudyTest(unittest.TestCase):
    def test_build_summary_computes_cold_warm_speedups_and_best_manifest(self):
        module = load_module()
        rows = [
            {
                "manifest_id": "vlm-one-shot-cpu-small",
                "backend": "cpu",
                "run_kind": "cold",
                "run_index": 0,
                "total_latency_ms": 5200.0,
                "primary_latency_ms": 5000.0,
                "validation_latency_ms": 200.0,
                "status": "pass",
            },
            {
                "manifest_id": "vlm-one-shot-cpu-small",
                "backend": "cpu",
                "run_kind": "warm",
                "run_index": 1,
                "total_latency_ms": 5050.0,
                "primary_latency_ms": 4850.0,
                "validation_latency_ms": 200.0,
                "status": "pass",
            },
            {
                "manifest_id": "vlm-one-shot-npu-small",
                "backend": "npu",
                "run_kind": "cold",
                "run_index": 0,
                "total_latency_ms": 5800.0,
                "primary_latency_ms": 5600.0,
                "validation_latency_ms": 200.0,
                "status": "pass",
            },
            {
                "manifest_id": "vlm-one-shot-npu-small",
                "backend": "npu",
                "run_kind": "warm",
                "run_index": 1,
                "total_latency_ms": 5700.0,
                "primary_latency_ms": 5500.0,
                "validation_latency_ms": 200.0,
                "status": "pass",
            },
        ]

        summary = module.build_summary(rows)

        self.assertEqual(summary["status"], "pass")
        self.assertEqual(summary["best_cold_manifest_id"], "vlm-one-shot-cpu-small")
        self.assertEqual(summary["best_warm_manifest_id"], "vlm-one-shot-cpu-small")
        self.assertAlmostEqual(
            summary["manifests"]["vlm-one-shot-cpu-small"]["warm_total_speedup"],
            5200.0 / 5050.0,
        )
        self.assertAlmostEqual(
            summary["manifests"]["vlm-one-shot-npu-small"]["warm_primary_speedup"],
            5600.0 / 5500.0,
        )

    def test_write_report_emits_json_markdown_and_html(self):
        module = load_module()
        summary = {
            "status": "pass",
            "manifest_count": 2,
            "run_count": 4,
            "best_cold_manifest_id": "vlm-one-shot-cpu-small",
            "best_warm_manifest_id": "vlm-one-shot-cpu-small",
            "manifests": {
                "vlm-one-shot-cpu-small": {
                    "backend": "cpu",
                    "cold_total_latency_ms": 5200.0,
                    "warm_total_latency_ms": 5050.0,
                    "cold_primary_latency_ms": 5000.0,
                    "warm_primary_latency_ms": 4850.0,
                    "warm_total_speedup": 5200.0 / 5050.0,
                    "warm_primary_speedup": 5000.0 / 4850.0,
                }
            },
        }
        rows = [
            {
                "manifest_id": "vlm-one-shot-cpu-small",
                "backend": "cpu",
                "run_kind": "cold",
                "run_index": 0,
                "total_latency_ms": 5200.0,
                "primary_latency_ms": 5000.0,
                "validation_latency_ms": 200.0,
                "status": "pass",
            }
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            module.write_report(output_dir, summary, rows)

            report_json = output_dir / "report.json"
            report_md = output_dir / "report.md"
            report_html = output_dir / "report.html"

            self.assertTrue(report_json.is_file())
            self.assertTrue(report_md.is_file())
            self.assertTrue(report_html.is_file())
            payload = json.loads(report_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_cold_manifest_id"], "vlm-one-shot-cpu-small")
            self.assertIn("FastVLM Warm-State Study", report_md.read_text(encoding="utf-8"))
            self.assertIn("vlm-one-shot-cpu-small", report_html.read_text(encoding="utf-8"))

    def test_cli_runs_repeated_manifest_pipeline_for_cpu_and_npu(self):
        module = load_module()

        class FakeResult:
            def __init__(self, manifest_id, latency):
                self.manifest_id = manifest_id
                self.status = "pass"
                self.total_latency_ms = latency
                self.metadata = {"primary_latency_ms": latency - 100.0, "validation_latency_ms": 100.0}
                self.output_text = "caption"
                self.stages = ()

        manifests = {
            "vlm_one_shot": [
                module.BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-cpu-small",
                    workload_id="vlm_one_shot",
                    stages=(module.StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                ),
                module.BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-npu-small",
                    workload_id="vlm_one_shot",
                    stages=(module.StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
                ),
            ]
        }

        def fake_run_manifest_pipeline(*, manifest, **_):
            latency = 5200.0 if manifest.manifest_id.endswith("cpu-small") else 5800.0
            return FakeResult(manifest.manifest_id, latency)

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module, "build_live_scheduler_candidate_manifests", return_value=manifests
        ), mock.patch.object(
            module, "run_manifest_pipeline", side_effect=fake_run_manifest_pipeline
        ):
            rc = module.main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "fastvlm_warm"),
                    "--warm-repeat-count",
                    "1",
                ]
            )

        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
