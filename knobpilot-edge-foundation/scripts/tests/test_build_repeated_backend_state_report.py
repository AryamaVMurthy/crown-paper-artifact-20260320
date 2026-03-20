import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_repeated_backend_state_report import build_report, write_report


class RepeatedBackendStateReportTest(unittest.TestCase):
    def test_build_report_synthesizes_repeated_state_winners_and_gaps(self):
        vlm_warm_rows = [
            {"manifest_id": "vlm-one-shot-cpu-small", "backend": "cpu", "run_kind": "warm", "total_latency_ms": 4971.0, "status": "pass", "semantic_pass": True},
            {"manifest_id": "vlm-one-shot-cpu-small", "backend": "cpu", "run_kind": "warm", "total_latency_ms": 5038.2, "status": "pass", "semantic_pass": True},
            {"manifest_id": "vlm-one-shot-npu-small", "backend": "npu", "run_kind": "warm", "total_latency_ms": 5665.6, "status": "pass", "semantic_pass": True},
            {"manifest_id": "vlm-one-shot-npu-small", "backend": "npu", "run_kind": "warm", "total_latency_ms": 5656.4, "status": "pass", "semantic_pass": True},
        ]
        vlm_reset_rows = [
            {"manifest_id": "vlm-one-shot-cpu-small", "backend": "cpu", "total_latency_ms": 5557.6, "status": "pass", "semantic_pass": True},
            {"manifest_id": "vlm-one-shot-cpu-small", "backend": "cpu", "total_latency_ms": 5570.5, "status": "pass", "semantic_pass": True},
            {"manifest_id": "vlm-one-shot-npu-small", "backend": "npu", "total_latency_ms": 5623.8, "status": "pass", "semantic_pass": True},
            {"manifest_id": "vlm-one-shot-npu-small", "backend": "npu", "total_latency_ms": 5598.6, "status": "pass", "semantic_pass": True},
        ]
        voice_warm_rows = [
            {"manifest_id": "voice-assistant-cpu-small", "total_latency_ms": 1493.0, "run_kind": "warm", "status": "pass", "semantic_pass": True},
            {"manifest_id": "voice-assistant-cpu-small", "total_latency_ms": 1479.4, "run_kind": "warm", "status": "pass", "semantic_pass": True},
            {"manifest_id": "voice-assistant-hybrid-small", "total_latency_ms": 656.9, "run_kind": "warm", "status": "pass", "semantic_pass": True},
            {"manifest_id": "voice-assistant-hybrid-small", "total_latency_ms": 676.8, "run_kind": "warm", "status": "pass", "semantic_pass": True},
            {"manifest_id": "voice-assistant-npu-small", "total_latency_ms": 4769.9, "run_kind": "warm", "status": "pass", "semantic_pass": True},
            {"manifest_id": "voice-assistant-npu-small", "total_latency_ms": 4770.4, "run_kind": "warm", "status": "pass", "semantic_pass": True},
        ]
        voice_reset_stream_report = {
            "status": "pass",
            "row_count": 4,
            "rows": [
                {"policy_id": "scheduler_support_cache_aware", "step_id": "step-002-voice-reset", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 689.29, "regret_ms": 0.0},
                {"policy_id": "scheduler_support_cache_aware", "step_id": "step-003-voice-reset", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 677.29, "regret_ms": 0.0},
                {"policy_id": "static_isolated_best", "step_id": "step-002-voice-reset", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 677.62, "regret_ms": 0.0},
                {"policy_id": "static_isolated_best", "step_id": "step-003-voice-reset", "selected_manifest_id": "voice-assistant-hybrid-small", "measured_latency_ms": 674.36, "regret_ms": 0.0},
            ],
            "summary": {
                "reset_step_count": 4,
                "stable_manifest_id": "voice-assistant-hybrid-small",
                "all_reset_regret_zero": True,
                "mean_reset_latency_ms": 679.64,
            },
        }
        rag_warm_stream_report = {
            "policies": [
                {
                    "policy_id": "scheduler_support_cache_aware",
                    "pass_rate": 1.0,
                    "steps": [
                        {"step_id": "step-002-rag-repeat", "workload_id": "multimodal_rag", "selected_manifest_ids": ["multimodal-rag-mixed-cpu"], "measured_latency_ms": {"mean": 6425.7}},
                        {"step_id": "step-003-rag-repeat", "workload_id": "multimodal_rag", "selected_manifest_ids": ["multimodal-rag-mixed-cpu"], "measured_latency_ms": {"mean": 6403.1}},
                    ],
                }
            ]
        }
        rag_reset_stream_report = {
            "policies": [
                {
                    "policy_id": "scheduler_support_cache_aware",
                    "pass_rate": 1.0,
                    "steps": [
                        {"step_id": "step-002-rag-reset", "workload_id": "multimodal_rag", "selected_manifest_ids": ["multimodal-rag-mixed-cpu"], "measured_latency_ms": {"mean": 6450.0}},
                        {"step_id": "step-003-rag-reset", "workload_id": "multimodal_rag", "selected_manifest_ids": ["multimodal-rag-mixed-cpu"], "measured_latency_ms": {"mean": 6460.0}},
                    ],
                }
            ]
        }

        report = build_report(
            vlm_warm_rows=vlm_warm_rows,
            vlm_reset_rows=vlm_reset_rows,
            voice_warm_rows=voice_warm_rows,
            voice_reset_stream_report=voice_reset_stream_report,
            rag_warm_stream_report=rag_warm_stream_report,
            rag_reset_stream_report=rag_reset_stream_report,
        )

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["summary"]["repeated_region_count"], 6)
        self.assertEqual(report["summary"]["coverage_gaps"], [])
        warm_vlm = next(
            row for row in report["rows"] if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "warm_cache"
        )
        self.assertEqual(warm_vlm["winner_backend_family"], "cpu")
        self.assertEqual(warm_vlm["repeat_count"], 2)
        reset_vlm = next(
            row for row in report["rows"] if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "true_reset"
        )
        self.assertEqual(reset_vlm["winner_backend_family"], "cpu")
        voice_warm = next(
            row for row in report["rows"] if row["workload_id"] == "voice_assistant" and row["state_regime"] == "warm_cache"
        )
        self.assertEqual(voice_warm["winner_backend_family"], "heterogeneous_cpu_npu")
        voice_reset = next(
            row for row in report["rows"] if row["workload_id"] == "voice_assistant" and row["state_regime"] == "true_reset"
        )
        self.assertEqual(voice_reset["winner_backend_family"], "heterogeneous_cpu_npu")
        self.assertEqual(voice_reset["evidence_note"], "reset-heavy live stream closure")
        rag_warm = next(
            row for row in report["rows"] if row["workload_id"] == "multimodal_rag" and row["state_regime"] == "warm_cache"
        )
        self.assertEqual(rag_warm["winner_backend_family"], "heterogeneous_npu_cpu_npu")
        rag_reset = next(
            row for row in report["rows"] if row["workload_id"] == "multimodal_rag" and row["state_regime"] == "true_reset"
        )
        self.assertEqual(rag_reset["winner_backend_family"], "heterogeneous_npu_cpu_npu")

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "workload_id": "voice_assistant",
                    "state_regime": "warm_cache",
                    "winner_backend_family": "heterogeneous_cpu_npu",
                    "winner_manifest_id": "voice-assistant-hybrid-small",
                    "repeat_count": 2,
                    "mean_latency_ms": 666.9,
                    "p50_latency_ms": 666.9,
                    "p95_latency_ms": 675.8,
                    "spread_ms": 19.9,
                    "evidence_note": "repeated direct warm-state study",
                }
            ],
            "summary": {"repeated_region_count": 1, "coverage_gaps": []},
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "report.md").is_file())
            self.assertTrue((out / "rows.csv").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["row_count"], 1)


if __name__ == "__main__":
    unittest.main()
