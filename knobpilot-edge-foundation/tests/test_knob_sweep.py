import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.knob_sweep import (
    build_default_runtime_states,
    build_exhaustive_workload_manifests,
    summarize_knob_sweep,
    write_knob_sweep_report,
)
from executor.manifests import RuntimeStateSnapshot
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


class KnobSweepTest(unittest.TestCase):
    def test_build_exhaustive_workload_manifests_covers_expected_cross_product(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)

        manifests = build_exhaustive_workload_manifests(registry=registry, catalog=catalog)

        self.assertEqual(len(manifests["vlm_one_shot"]), 36)
        self.assertEqual(len(manifests["voice_assistant"]), 648)
        self.assertEqual(len(manifests["multimodal_rag"]), 23328)

    def test_build_default_runtime_states_matches_expected_scenarios(self):
        states = build_default_runtime_states()

        self.assertEqual(set(states.keys()), {
            "nominal",
            "warm_cache",
            "thermal_pressure",
            "queue_backlog",
        })
        self.assertIsInstance(states["nominal"], RuntimeStateSnapshot)

    def test_summarize_and_write_knob_sweep_report_emit_expected_artifacts(self):
        rows = [
            {
                "scenario_id": "nominal",
                "workload_id": "vlm_one_shot",
                "manifest_id": "m_cpu",
                "score": 10.0,
                "estimate": {
                    "total_latency_ms": 1000.0,
                    "peak_memory_mb": 100.0,
                    "quality_score": 0.8,
                    "fully_calibrated": True,
                },
                "policy": "baseline",
                "stage_backends": ["cpu"],
                "knobs": {"visual_tokens": 256},
            },
            {
                "scenario_id": "nominal",
                "workload_id": "vlm_one_shot",
                "manifest_id": "m_npu",
                "score": 20.0,
                "estimate": {
                    "total_latency_ms": 250.0,
                    "peak_memory_mb": 90.0,
                    "quality_score": 0.8,
                    "fully_calibrated": True,
                },
                "policy": "support_aware",
                "stage_backends": ["npu"],
                "knobs": {"visual_tokens": 96},
            },
        ]

        summary = summarize_knob_sweep(rows)

        self.assertEqual(summary["scenario_count"], 1)
        self.assertEqual(summary["row_count"], 2)
        nominal = summary["scenarios"]["nominal"]["workloads"]["vlm_one_shot"]
        self.assertEqual(nominal["best_by_latency"]["manifest_id"], "m_npu")
        self.assertEqual(nominal["best_by_score"]["manifest_id"], "m_npu")
        self.assertEqual(nominal["baseline_manifest_id"], "m_cpu")
        self.assertAlmostEqual(nominal["best_latency_speedup_vs_baseline"], 4.0)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "sweep"
            write_knob_sweep_report(output_dir=output_dir, summary=summary, rows=rows)
            self.assertTrue((output_dir / "summary.json").is_file())
            self.assertTrue((output_dir / "surface.csv").is_file())
            self.assertTrue((output_dir / "report.md").is_file())
            self.assertTrue((output_dir / "report.html").is_file())


if __name__ == "__main__":
    unittest.main()
