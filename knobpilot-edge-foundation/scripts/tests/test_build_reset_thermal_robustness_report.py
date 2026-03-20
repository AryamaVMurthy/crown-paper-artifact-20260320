import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_reset_thermal_robustness_report import build_report, write_report


class ResetThermalRobustnessReportTest(unittest.TestCase):
    def test_build_report_separates_direct_and_modeled_state_evidence(self):
        baseline_rows = [
            {
                "workload_id": "vlm_one_shot",
                "scheduler_manifest": "vlm-one-shot-cpu-small",
                "scheduler_latency_ms": 4847.49,
                "speedup_vs_baseline": 1.0,
            },
            {
                "workload_id": "voice_assistant",
                "scheduler_manifest": "voice-assistant-hybrid-small",
                "scheduler_latency_ms": 644.91,
                "speedup_vs_baseline": 2.28613335409497,
            },
            {
                "workload_id": "multimodal_rag",
                "scheduler_manifest": "multimodal-rag-mixed-cpu",
                "scheduler_latency_ms": 6506.12,
                "speedup_vs_baseline": 1.267771160437528,
            },
        ]
        warm_summary = {
            "manifests": {
                "vlm-one-shot-cpu-small": {
                    "backend": "cpu",
                    "warm_total_latency_ms": 5004.642251005862,
                    "cold_total_latency_ms": 4819.388359988807,
                },
                "vlm-one-shot-npu-small": {
                    "backend": "npu",
                    "warm_total_latency_ms": 5661.060233498574,
                    "cold_total_latency_ms": 5671.631943012471,
                },
            }
        }
        reset_summary = {
            "manifests": {
                "vlm-one-shot-cpu-small": {
                    "backend": "cpu",
                    "mean_total_latency_ms": 5640.6114792014705,
                },
                "vlm-one-shot-npu-small": {
                    "backend": "npu",
                    "mean_total_latency_ms": 5637.013664803817,
                },
            }
        }
        voice_warm_summary = {
            "manifests": {
                "voice-assistant-cpu-small": {
                    "primary_stage_ids": ["whisper.cpu", "gemma270.cpu"],
                    "cold_total_latency_ms": 1512.9113130050246,
                    "warm_total_latency_ms": 1486.2634494948434,
                },
                "voice-assistant-hybrid-small": {
                    "primary_stage_ids": ["whisper.cpu", "gemma270.npu"],
                    "cold_total_latency_ms": 661.064,
                    "warm_total_latency_ms": 666.9214999999999,
                },
                "voice-assistant-npu-small": {
                    "primary_stage_ids": ["whisper.npu", "gemma270.npu"],
                    "cold_total_latency_ms": 4768.985,
                    "warm_total_latency_ms": 4770.24,
                },
            }
        }
        hardware_summary = {
            "scenarios": {
                "thermal_pressure": {
                    "workloads": {
                        "vlm_one_shot": {
                            "best_profile": {
                                "manifest_id": "vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1",
                                "latency_ms": 2359.966908,
                            },
                            "best_speedup_vs_baseline": 2.063372001316215,
                        },
                        "voice_assistant": {
                            "best_profile": {
                                "manifest_id": "voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam2.ctx1024.out128",
                                "latency_ms": 390.235309,
                            },
                            "best_speedup_vs_baseline": 3.0300337609890655,
                        },
                        "multimodal_rag": {
                            "best_profile": {
                                "manifest_id": "multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out128",
                                "latency_ms": 2883.153204,
                            },
                            "best_speedup_vs_baseline": 2.194209845395368,
                        },
                    }
                },
                "warm_cache": {
                    "workloads": {
                        "vlm_one_shot": {
                            "best_profile": {
                                "manifest_id": "vlm_one_shot__fastvlm.npu@fastvlm.img512.tokens96.frames1",
                                "latency_ms": 251.473371,
                            },
                            "best_speedup_vs_baseline": 19.276353685973373,
                        }
                    }
                },
            }
        }

        report = build_report(
            baseline_rows=baseline_rows,
            warm_summary=warm_summary,
            reset_summary=reset_summary,
            voice_warm_summary=voice_warm_summary,
            hardware_summary=hardware_summary,
        )

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["summary"]["direct_live_flips"], 1)
        self.assertEqual(report["summary"]["modeled_headroom_flips"], 1)
        direct_warm_vlm = next(
            row
            for row in report["rows"]
            if row["workload_id"] == "vlm_one_shot"
            and row["state_regime"] == "warm_cache"
            and row["evidence_class"] == "direct_live"
        )
        self.assertEqual(direct_warm_vlm["winner_backend_family"], "cpu")
        reset_vlm = next(
            row
            for row in report["rows"]
            if row["workload_id"] == "vlm_one_shot"
            and row["state_regime"] == "true_reset"
        )
        self.assertEqual(reset_vlm["winner_backend_family"], "npu_only")
        thermal_voice = next(
            row
            for row in report["rows"]
            if row["workload_id"] == "voice_assistant"
            and row["state_regime"] == "thermal_pressure"
        )
        self.assertEqual(thermal_voice["winner_backend_family"], "heterogeneous_cpu_npu")
        headroom_vlm = next(
            row
            for row in report["rows"]
            if row["workload_id"] == "vlm_one_shot"
            and row["state_regime"] == "warm_cache_headroom"
        )
        self.assertEqual(headroom_vlm["winner_backend_family"], "npu_only")
        self.assertAlmostEqual(headroom_vlm["headline_speedup"], 19.276353685973373)

    def test_write_report_emits_json_csv_and_markdown(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "workload_id": "vlm_one_shot",
                    "evidence_class": "direct_live",
                    "state_regime": "warm_cache",
                    "winner_backend_family": "cpu",
                    "winner_id": "vlm-one-shot-cpu-small",
                    "winner_latency_ms": 5004.64,
                    "headline_speedup": 0.96,
                    "interpretation": "warm state does not invert the direct live winner",
                }
            ],
            "summary": {"direct_live_flips": 0, "modeled_headroom_flips": 0},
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
