import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_vtcm_aware_ablation_report import build_report, write_report


class VtcmAwareAblationReportTest(unittest.TestCase):
    def test_build_report_finds_where_vtcm_changes_best_profile(self):
        cache_summary = {
            "scenarios": {
                "nominal": {
                    "workloads": {
                        "vlm_one_shot": {
                            "best_profile": {"profile_id": "measured_cpu_cache_warm", "manifest_id": "vlm_one_shot__fastvlm.cpu"},
                            "best_speedup_vs_baseline": 2.06,
                        }
                    }
                },
                "warm_cache": {
                    "workloads": {
                        "vlm_one_shot": {
                            "best_profile": {"profile_id": "doc_modeled_cache_hot", "manifest_id": "vlm_one_shot__fastvlm.npu"},
                            "best_speedup_vs_baseline": 19.27,
                        },
                        "voice_assistant": {
                            "best_profile": {"profile_id": "measured_cpu_cache_warm", "manifest_id": "voice_assistant__whisper.cpu__gemma270.npu"},
                            "best_speedup_vs_baseline": 3.32,
                        },
                    }
                },
            }
        }
        vtcm_summary = {
            "scenarios": {
                "nominal": {
                    "workloads": {
                        "vlm_one_shot": {
                            "best_profile": {"profile_id": "doc_modeled_cache_hot", "manifest_id": "vlm_one_shot__fastvlm.cpu"},
                            "best_speedup_vs_baseline": 1.02,
                        }
                    }
                },
                "warm_cache": {
                    "workloads": {
                        "vlm_one_shot": {
                            "best_profile": {"profile_id": "measured_npu_vtcm_8mb", "manifest_id": "vlm_one_shot__fastvlm.npu"},
                            "best_speedup_vs_baseline": 20.55,
                        },
                        "voice_assistant": {
                            "best_profile": {"profile_id": "doc_modeled_cache_hot", "manifest_id": "voice_assistant__whisper.cpu__gemma270.npu"},
                            "best_speedup_vs_baseline": 1.78,
                        },
                    }
                },
            }
        }
        gemma1b_vtcm_summary = {
            "best_vtcm_size_mb": 8,
            "best_speedup_vs_baseline": 1.2852571176340766,
            "best_latency_ms": 72.496,
            "baseline_latency_ms": 93.176,
        }

        report = build_report(
            cache_summary=cache_summary,
            vtcm_summary=vtcm_summary,
            gemma1b_vtcm_summary=gemma1b_vtcm_summary,
        )

        self.assertEqual(report["status"], "pass")
        changed = next(
            row
            for row in report["rows"]
            if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "warm_cache"
        )
        self.assertFalse(changed["winner_changed"])
        self.assertTrue(changed["profile_changed"])
        self.assertEqual(changed["vtcm_best_profile_id"], "measured_npu_vtcm_8mb")
        unchanged = next(
            row
            for row in report["rows"]
            if row["workload_id"] == "voice_assistant" and row["state_regime"] == "warm_cache"
        )
        self.assertFalse(unchanged["winner_changed"])
        self.assertTrue(unchanged["profile_changed"])
        self.assertEqual(report["summary"]["winner_change_count"], 1)
        self.assertEqual(report["summary"]["profile_change_count"], 4)

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "rows": [
                {
                    "state_regime": "warm_cache",
                    "workload_id": "vlm_one_shot",
                    "cache_best_manifest_id": "vlm_one_shot__fastvlm.npu",
                    "vtcm_best_manifest_id": "vlm_one_shot__fastvlm.npu",
                    "cache_best_profile_id": "doc_modeled_cache_hot",
                    "vtcm_best_profile_id": "measured_npu_vtcm_8mb",
                    "cache_speedup": 19.27,
                    "vtcm_speedup": 20.55,
                    "winner_changed": False,
                    "profile_changed": True,
                    "interpretation": "VTCM changes the winning profile in warm-cache VLM",
                }
            ],
            "summary": {"winner_change_count": 0, "profile_change_count": 1, "row_count": 1},
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = pathlib.Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").is_file())
            self.assertTrue((out / "rows.csv").is_file())
            self.assertTrue((out / "report.md").is_file())
            payload = json.loads((out / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["profile_change_count"], 1)


if __name__ == "__main__":
    unittest.main()
