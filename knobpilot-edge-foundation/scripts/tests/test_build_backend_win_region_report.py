import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.build_backend_win_region_report import build_report, write_report


class BackendWinRegionReportTest(unittest.TestCase):
    def test_build_report_synthesizes_retained_state_backend_winners(self):
        baseline_rows = [
            {
                "workload_id": "voice_assistant",
                "scheduler_manifest": "voice-assistant-hybrid-small",
                "speedup_vs_baseline": 2.286,
            },
            {
                "workload_id": "multimodal_rag",
                "scheduler_manifest": "multimodal-rag-mixed-cpu",
                "speedup_vs_baseline": 1.268,
            },
            {
                "workload_id": "vlm_one_shot",
                "scheduler_manifest": "vlm-one-shot-cpu-small",
                "speedup_vs_baseline": 1.0,
            },
        ]
        ownership_summary = [
            {
                "workload_id": "voice_assistant",
                "best_manifest_id": "voice-assistant-hybrid-small",
                "best_backend_pattern": "cpu->npu",
                "ownership_class": "heterogeneous",
            },
            {
                "workload_id": "multimodal_rag",
                "best_manifest_id": "multimodal-rag-mixed-cpu",
                "best_backend_pattern": "npu->cpu->npu",
                "ownership_class": "heterogeneous",
            },
            {
                "workload_id": "vlm_one_shot",
                "best_manifest_id": "vlm-one-shot-cpu-small",
                "best_backend_pattern": "cpu",
                "ownership_class": "homogeneous",
            },
        ]
        warm_summary = {
            "manifests": {
                "vlm-one-shot-cpu-small": {"backend": "cpu", "warm_total_speedup": 0.962984},
                "vlm-one-shot-npu-small": {"backend": "npu", "warm_total_speedup": 1.001867},
            }
        }
        reset_summary = {
            "manifests": {
                "vlm-one-shot-cpu-small": {"backend": "cpu", "mean_total_latency_ms": 5640.6114792014705},
                "vlm-one-shot-npu-small": {"backend": "npu", "mean_total_latency_ms": 5637.013664803817},
            }
        }
        resident_surface = {
            "best_request_count": 64,
            "best_num_cpu_threads": 8,
            "best_preload_inclusive_speedup": 16.050009211767804,
        }

        report = build_report(
            baseline_rows=baseline_rows,
            ownership_summary=ownership_summary,
            warm_summary=warm_summary,
            reset_summary=reset_summary,
            resident_surface=resident_surface,
        )

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["row_count"], 6)
        warm_vlm = next(
            row for row in report["rows"] if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "warm_cache"
        )
        self.assertEqual(warm_vlm["winner_backend_family"], "npu_only")
        self.assertIn("warm-state study", warm_vlm["evidence_note"])
        reset_vlm = next(
            row for row in report["rows"] if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "true_reset"
        )
        self.assertEqual(reset_vlm["winner_backend_family"], "npu_only")
        resident = next(
            row for row in report["rows"] if row["workload_id"] == "gemma1b_cpu_resident_window"
        )
        self.assertEqual(resident["winner_backend_family"], "cpu")
        self.assertAlmostEqual(resident["headline_speedup"], 16.050009211767804)

    def test_write_report_emits_files(self):
        report = {
            "status": "pass",
            "row_count": 1,
            "rows": [
                {
                    "workload_id": "voice_assistant",
                    "state_regime": "cold_cache",
                    "winner_backend_family": "heterogeneous_cpu_npu",
                    "winner_manifest_id": "voice-assistant-hybrid-small",
                    "ownership_class": "heterogeneous",
                    "headline_speedup": 2.286,
                    "evidence_note": "live baseline suite",
                }
            ],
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
