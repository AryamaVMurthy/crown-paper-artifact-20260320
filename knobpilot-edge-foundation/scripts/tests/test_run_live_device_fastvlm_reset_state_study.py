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
        / "run_live_device_fastvlm_reset_state_study.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_fastvlm_reset_state_study",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceFastVlmResetStateStudyTest(unittest.TestCase):
    def test_build_summary_tracks_failures_and_best_reset_manifest(self):
        module = load_module()
        rows = [
            {
                "manifest_id": "vlm-one-shot-cpu-small",
                "backend": "cpu",
                "run_index": 0,
                "status": "error",
                "total_latency_ms": 0.0,
                "primary_latency_ms": 0.0,
                "validation_latency_ms": 0.0,
                "semantic_pass": False,
                "error": "rc=139",
            },
            {
                "manifest_id": "vlm-one-shot-cpu-small",
                "backend": "cpu",
                "run_index": 1,
                "status": "pass",
                "total_latency_ms": 5200.0,
                "primary_latency_ms": 5000.0,
                "validation_latency_ms": 200.0,
                "semantic_pass": True,
                "error": None,
            },
            {
                "manifest_id": "vlm-one-shot-npu-small",
                "backend": "npu",
                "run_index": 0,
                "status": "pass",
                "total_latency_ms": 4300.0,
                "primary_latency_ms": 4100.0,
                "validation_latency_ms": 200.0,
                "semantic_pass": True,
                "error": None,
            },
            {
                "manifest_id": "vlm-one-shot-npu-small",
                "backend": "npu",
                "run_index": 1,
                "status": "pass",
                "total_latency_ms": 4400.0,
                "primary_latency_ms": 4200.0,
                "validation_latency_ms": 200.0,
                "semantic_pass": True,
                "error": None,
            },
        ]

        summary = module.build_summary(rows)

        self.assertEqual(summary["status"], "fail")
        self.assertEqual(summary["best_reset_manifest_id"], "vlm-one-shot-npu-small")
        self.assertEqual(summary["manifests"]["vlm-one-shot-cpu-small"]["fail_count"], 1)
        self.assertEqual(summary["manifests"]["vlm-one-shot-cpu-small"]["crash_count"], 1)
        self.assertAlmostEqual(
            summary["manifests"]["vlm-one-shot-npu-small"]["mean_total_latency_ms"],
            4350.0,
        )

    def test_write_report_emits_json_markdown_and_html(self):
        module = load_module()
        summary = {
            "status": "fail",
            "manifest_count": 2,
            "run_count": 4,
            "repeat_count": 2,
            "best_reset_manifest_id": "vlm-one-shot-npu-small",
            "reset_stage_ids": ["fastvlm.cpu", "fastvlm.npu"],
            "manifests": {
                "vlm-one-shot-npu-small": {
                    "backend": "npu",
                    "pass_count": 2,
                    "fail_count": 0,
                    "crash_count": 0,
                    "mean_total_latency_ms": 4350.0,
                    "mean_primary_latency_ms": 4150.0,
                    "mean_validation_latency_ms": 200.0,
                    "all_semantic_pass": True,
                    "failure_reasons": [],
                }
            },
        }
        rows = [
            {
                "manifest_id": "vlm-one-shot-npu-small",
                "backend": "npu",
                "run_index": 0,
                "status": "pass",
                "total_latency_ms": 4300.0,
                "primary_latency_ms": 4100.0,
                "validation_latency_ms": 200.0,
                "semantic_pass": True,
                "error": None,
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
            self.assertEqual(payload["summary"]["best_reset_manifest_id"], "vlm-one-shot-npu-small")
            self.assertIn("FastVLM Reset-State Study", report_md.read_text(encoding="utf-8"))
            self.assertIn("vlm-one-shot-npu-small", report_html.read_text(encoding="utf-8"))

    def test_cli_runs_repeated_manifest_pipeline_with_runtime_reset_stage_ids(self):
        module = load_module()

        class FakeResult:
            def __init__(self, manifest_id, latency):
                self.manifest_id = manifest_id
                self.status = "pass"
                self.total_latency_ms = latency
                self.metadata = {
                    "primary_latency_ms": latency - 100.0,
                    "validation_latency_ms": 100.0,
                    "semantic_pass": True,
                }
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
        captured_reset_stage_ids: list[tuple[str, ...] | None] = []

        def fake_run_manifest_pipeline(*, manifest, **kwargs):
            captured_reset_stage_ids.append(kwargs.get("runtime_reset_stage_ids"))
            latency = 5200.0 if manifest.manifest_id.endswith("cpu-small") else 4300.0
            return FakeResult(manifest.manifest_id, latency)

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module, "build_live_scheduler_candidate_manifests", return_value=manifests
        ), mock.patch.object(
            module, "run_manifest_pipeline", side_effect=fake_run_manifest_pipeline
        ):
            rc = module.main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "fastvlm_reset"),
                    "--repeat-count",
                    "2",
                ]
            )

        self.assertEqual(rc, 0)
        self.assertEqual(
            captured_reset_stage_ids,
            [("fastvlm.cpu", "fastvlm.npu")] * 4,
        )


if __name__ == "__main__":
    unittest.main()
