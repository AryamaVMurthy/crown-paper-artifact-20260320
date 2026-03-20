import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.ingest import build_repo_measured_context
from simulator.model import (
    DEFAULT_CALIBRATION_VARIANT_ID,
    CalibrationSample,
    HybridSimulator,
)
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


class RepoMeasuredIngestTest(unittest.TestCase):
    def test_repo_measured_context_parses_current_workspace_artifacts(self):
        context = build_repo_measured_context(REPO_ROOT)

        stage_ids = {sample.stage_id for sample in context.calibration_samples}
        self.assertIn("fastvlm.cpu", stage_ids)
        self.assertIn("fastvlm.npu", stage_ids)
        self.assertIn("gemma1b.cpu", stage_ids)
        self.assertIn("gemma270.cpu", stage_ids)
        self.assertIn("embeddinggemma.gpu", stage_ids)
        self.assertIn("whisper.npu", stage_ids)

        fastvlm_cpu = next(
            sample for sample in context.calibration_samples if sample.stage_id == "fastvlm.cpu"
        )
        fastvlm_npu = next(
            sample for sample in context.calibration_samples if sample.stage_id == "fastvlm.npu"
        )
        gemma1b_cpu = next(
            sample for sample in context.calibration_samples if sample.stage_id == "gemma1b.cpu"
        )
        whisper_npu = next(
            sample for sample in context.calibration_samples if sample.stage_id == "whisper.npu"
        )
        gemma270_cpu = next(
            sample for sample in context.calibration_samples if sample.stage_id == "gemma270.cpu"
        )

        self.assertLess(fastvlm_cpu.latency_ms, 400.0)
        self.assertGreater(fastvlm_cpu.cold_load_penalty_ms, 4000.0)
        self.assertLess(fastvlm_npu.latency_ms, 600.0)
        self.assertGreater(fastvlm_npu.cold_load_penalty_ms, 5000.0)
        self.assertAlmostEqual(gemma1b_cpu.cold_load_penalty_ms, 1687.94, places=2)
        self.assertAlmostEqual(whisper_npu.latency_ms, 321.0, places=2)
        self.assertGreater(gemma270_cpu.latency_ms, 100.0)
        self.assertGreater(context.experiment_results["best_visual_ttft_speedup"], 2.7)
        self.assertEqual(len(context.experiment_results["fastvlm_variant_observations"]), 6)
        ttft_samples = [
            sample
            for sample in context.calibration_samples
            if sample.stage_id == "fastvlm.npu" and sample.measurement_kind == "ttft_ms"
        ]
        self.assertEqual(len(ttft_samples), 6)
        warm_samples = [
            sample
            for sample in context.calibration_samples
            if sample.measurement_kind == "warm_stage_total_latency_ms"
        ]
        self.assertEqual(
            {(sample.stage_id, sample.backend) for sample in warm_samples},
            {("fastvlm.cpu", "cpu"), ("fastvlm.npu", "npu")},
        )
        fastvlm_cpu_warm = next(
            sample
            for sample in warm_samples
            if sample.stage_id == "fastvlm.cpu"
        )
        fastvlm_npu_warm = next(
            sample
            for sample in warm_samples
            if sample.stage_id == "fastvlm.npu"
        )
        self.assertGreater(fastvlm_cpu_warm.latency_ms, 4900.0)
        self.assertGreater(fastvlm_npu_warm.latency_ms, 5600.0)
        self.assertIn("gpu_qualification", context.open_problems)
        self.assertEqual(
            context.backend_matrix["FastVLM-0.5B"],
            {"cpu": "PASS", "gpu": "FAIL", "npu": "PASS"},
        )

    def test_stage_default_calibration_sample_is_used_when_variant_specific_sample_missing(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id=DEFAULT_CALIBRATION_VARIANT_ID,
                    backend="npu",
                    latency_ms=55.0,
                    peak_memory_mb=700.0,
                    transfer_mb=None,
                    quality_score=None,
                    cold_load_penalty_ms=1200.0,
                    source="unit-test",
                )
            ]
        )

        from executor.manifests import RuntimeStateSnapshot

        estimate = simulator.estimate_stage(
            stage=registry["gemma270.npu"],
            variant=catalog.get("gemma.greedy.ctx1024.out32"),
            runtime_state=RuntimeStateSnapshot(
                queue_depth=0,
                thermal_headroom=1.0,
                hot_stage_ids=(),
                is_stream_reset=False,
            ),
        )

        self.assertAlmostEqual(estimate.latency_ms, 55.0 + 1200.0, places=3)
        self.assertEqual(estimate.calibration_source, "unit-test")
        self.assertGreater(estimate.transfer_mb, 0.0)
        self.assertGreater(estimate.quality_score, 0.0)

    def test_measured_bundle_cli_writes_expected_outputs(self):
        script_path = REPO_ROOT / "scripts" / "build_knobpilot_measured_bundle.py"

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "bundle"
            subprocess.run(
                [
                    sys.executable,
                    str(script_path),
                    "--output-dir",
                    str(output_dir),
                ],
                check=True,
            )

            expected = {
                "acceptance_report.json",
                "acceptance_report.md",
                "acceptance_report.html",
                "backend_matrix.json",
                "calibration_samples.json",
                "experiment_results.json",
                "open_problems.json",
                "scored_workloads.json",
                "simulator_error.json",
                "simulator_verification.json",
                "simulator_verification.html",
                "workload_comparisons.json",
                "autoresearch_seed.json",
                "report.md",
                "report.html",
            }
            self.assertTrue(expected.issubset({path.name for path in output_dir.iterdir()}))

            report_payload = json.loads((output_dir / "experiment_results.json").read_text(encoding="utf-8"))
            self.assertIn("best_visual_ttft_speedup", report_payload)
            self.assertGreater(report_payload["best_visual_ttft_speedup"], 2.0)
            self.assertEqual(len(report_payload["workload_comparisons"]), 3)
            for row in report_payload["workload_comparisons"]:
                self.assertEqual(
                    row["comparison_type"],
                    "calibrated_stage_composed_from_measured_lanes",
                )
                self.assertTrue(row["evidence_sources"])
                self.assertEqual(row["uncalibrated_stage_ids"], [])

            simulator_payload = json.loads(
                (output_dir / "simulator_verification.json").read_text(encoding="utf-8")
            )
            self.assertEqual(simulator_payload["status"], "calibrated_variant_holdout")
            self.assertEqual(simulator_payload["variant_best_match_rate"], 1.0)
            self.assertIsNotNone(simulator_payload["variant_latency_mape"])
            self.assertIsNotNone(simulator_payload["variant_top3_recall"])
            self.assertEqual(len(simulator_payload["variant_holdout_results"]), 1)

            acceptance_payload = json.loads(
                (output_dir / "acceptance_report.json").read_text(encoding="utf-8")
            )
            self.assertEqual(acceptance_payload["overall_status"], "pass")
            self.assertEqual(acceptance_payload["fail_count"], 0)
            checks = {check["check_id"]: check for check in acceptance_payload["checks"]}
            self.assertEqual(
                checks["fastvlm_variant_observation_coverage"]["status"],
                "pass",
            )
            self.assertEqual(
                checks["simulator_variant_holdout_rows"]["status"],
                "pass",
            )
            self.assertEqual(
                checks["workload_comparison_evidence_binding"]["status"],
                "pass",
            )
            self.assertEqual(
                checks["selected_manifests_fully_calibrated"]["status"],
                "pass",
            )


if __name__ == "__main__":
    unittest.main()
