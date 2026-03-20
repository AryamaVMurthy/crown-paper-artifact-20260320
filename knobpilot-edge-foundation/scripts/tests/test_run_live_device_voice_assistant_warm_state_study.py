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
        / "run_live_device_voice_assistant_warm_state_study.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_voice_assistant_warm_state_study",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunLiveDeviceVoiceAssistantWarmStateStudyTest(unittest.TestCase):
    def test_build_summary_computes_cold_warm_speedups_and_best_manifest(self):
        module = load_module()
        rows = [
            {
                "manifest_id": "voice-assistant-cpu-small",
                "run_kind": "cold",
                "run_index": 0,
                "total_latency_ms": 1200.0,
                "primary_latency_ms": 1100.0,
                "validation_latency_ms": 100.0,
                "status": "pass",
                "primary_stage_ids": ["whisper.cpu", "gemma270.cpu"],
            },
            {
                "manifest_id": "voice-assistant-cpu-small",
                "run_kind": "warm",
                "run_index": 1,
                "total_latency_ms": 1180.0,
                "primary_latency_ms": 1080.0,
                "validation_latency_ms": 100.0,
                "status": "pass",
                "primary_stage_ids": ["whisper.cpu", "gemma270.cpu"],
            },
            {
                "manifest_id": "voice-assistant-hybrid-small",
                "run_kind": "cold",
                "run_index": 0,
                "total_latency_ms": 700.0,
                "primary_latency_ms": 650.0,
                "validation_latency_ms": 50.0,
                "status": "pass",
                "primary_stage_ids": ["whisper.cpu", "gemma270.npu"],
            },
            {
                "manifest_id": "voice-assistant-hybrid-small",
                "run_kind": "warm",
                "run_index": 1,
                "total_latency_ms": 680.0,
                "primary_latency_ms": 630.0,
                "validation_latency_ms": 50.0,
                "status": "pass",
                "primary_stage_ids": ["whisper.cpu", "gemma270.npu"],
            },
            {
                "manifest_id": "voice-assistant-npu-small",
                "run_kind": "cold",
                "run_index": 0,
                "total_latency_ms": 900.0,
                "primary_latency_ms": 850.0,
                "validation_latency_ms": 50.0,
                "status": "pass",
                "primary_stage_ids": ["whisper.npu", "gemma270.npu"],
            },
            {
                "manifest_id": "voice-assistant-npu-small",
                "run_kind": "warm",
                "run_index": 1,
                "total_latency_ms": 620.0,
                "primary_latency_ms": 570.0,
                "validation_latency_ms": 50.0,
                "status": "pass",
                "primary_stage_ids": ["whisper.npu", "gemma270.npu"],
            },
        ]

        summary = module.build_summary(rows)

        self.assertEqual(summary["status"], "pass")
        self.assertEqual(summary["best_cold_manifest_id"], "voice-assistant-hybrid-small")
        self.assertEqual(summary["best_warm_manifest_id"], "voice-assistant-npu-small")
        self.assertAlmostEqual(
            summary["manifests"]["voice-assistant-npu-small"]["warm_total_speedup"],
            900.0 / 620.0,
        )

    def test_write_report_emits_json_markdown_and_html(self):
        module = load_module()
        summary = {
            "status": "pass",
            "manifest_count": 3,
            "run_count": 6,
            "best_cold_manifest_id": "voice-assistant-hybrid-small",
            "best_warm_manifest_id": "voice-assistant-npu-small",
            "manifests": {
                "voice-assistant-npu-small": {
                    "cold_total_latency_ms": 900.0,
                    "warm_total_latency_ms": 620.0,
                    "cold_primary_latency_ms": 850.0,
                    "warm_primary_latency_ms": 570.0,
                    "warm_total_speedup": 900.0 / 620.0,
                    "warm_primary_speedup": 850.0 / 570.0,
                }
            },
        }
        rows = [
            {
                "manifest_id": "voice-assistant-npu-small",
                "run_kind": "cold",
                "run_index": 0,
                "total_latency_ms": 900.0,
                "primary_latency_ms": 850.0,
                "validation_latency_ms": 50.0,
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
            self.assertEqual(payload["summary"]["best_warm_manifest_id"], "voice-assistant-npu-small")
            self.assertIn("Voice Assistant Warm-State Study", report_md.read_text(encoding="utf-8"))
            self.assertIn("voice-assistant-npu-small", report_html.read_text(encoding="utf-8"))

    def test_cli_runs_repeated_manifest_pipeline_for_all_three_manifests(self):
        module = load_module()

        class FakeResult:
            def __init__(self, manifest_id, latency, primary_stage_ids):
                self.manifest_id = manifest_id
                self.status = "pass"
                self.total_latency_ms = latency
                self.metadata = {
                    "primary_latency_ms": latency - 50.0,
                    "validation_latency_ms": 50.0,
                    "semantic_pass": True,
                    "primary_stage_ids": primary_stage_ids,
                }
                self.output_text = "Yes"
                self.stages = ()

        manifests = {
            "voice_assistant": [
                module.BenchmarkRunManifest(
                    manifest_id="voice-assistant-cpu-small",
                    workload_id="voice_assistant",
                    stages=(),
                ),
                module.BenchmarkRunManifest(
                    manifest_id="voice-assistant-hybrid-small",
                    workload_id="voice_assistant",
                    stages=(),
                ),
                module.BenchmarkRunManifest(
                    manifest_id="voice-assistant-npu-small",
                    workload_id="voice_assistant",
                    stages=(),
                ),
            ]
        }

        def fake_run_manifest_pipeline(*, manifest, **_):
            if manifest.manifest_id == "voice-assistant-cpu-small":
                return FakeResult(manifest.manifest_id, 1200.0, ["whisper.cpu", "gemma270.cpu"])
            if manifest.manifest_id == "voice-assistant-hybrid-small":
                return FakeResult(manifest.manifest_id, 700.0, ["whisper.cpu", "gemma270.npu"])
            return FakeResult(manifest.manifest_id, 620.0, ["whisper.npu", "gemma270.npu"])

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch.object(
            module, "build_live_scheduler_candidate_manifests", return_value=manifests
        ), mock.patch.object(
            module, "run_manifest_pipeline", side_effect=fake_run_manifest_pipeline
        ):
            rc = module.main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "voice_warm"),
                    "--warm-repeat-count",
                    "1",
                ]
            )

        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
