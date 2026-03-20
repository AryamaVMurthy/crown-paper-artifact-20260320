import pathlib
import sys
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.reporting import build_before_after_comparison
from eval.ingest import build_repo_measured_context
from executor.manifests import (
    BenchmarkRunManifest,
    RuntimeStateSnapshot,
    StageExecutionSpec,
)
from executor.workloads import build_default_workload_manifests
from executor.workloads import (
    build_live_scheduler_candidate_manifests,
    build_live_scheduler_exclusions,
    build_quality_bounded_candidate_manifests,
)
from scheduler.planner import SupportAwareScheduler
from simulator.model import CalibrationSample, DEFAULT_CALIBRATION_VARIANT_ID, HybridSimulator
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


class KnobPilotFoundationTest(unittest.TestCase):
    def test_default_registry_contains_verified_stage_lanes(self):
        registry = build_default_registry()

        self.assertIn("fastvlm.cpu", registry)
        self.assertIn("fastvlm.npu", registry)
        self.assertTrue(registry["fastvlm.npu"].hybrid_allowed)
        self.assertEqual(registry["embeddinggemma.gpu"].backend, "gpu")
        self.assertEqual(registry["whisper.npu"].family, "whisper")

    def test_default_catalog_builds_discrete_variants(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)

        fastvlm_variants = catalog.variants_for_family("fastvlm")
        gemma_variants = catalog.variants_for_family("gemma")
        whisper_variants = catalog.variants_for_family("whisper")
        retrieval_variants = catalog.variants_for_family("embedding_retrieval")

        self.assertGreaterEqual(len(fastvlm_variants), 9)
        fastvlm_ids = {variant.variant_id for variant in fastvlm_variants}
        self.assertIn("fastvlm.img512.tokens128.frames1", fastvlm_ids)
        self.assertIn("fastvlm.img512.tokens224.frames1", fastvlm_ids)
        self.assertGreaterEqual(len(gemma_variants), 9)
        self.assertGreaterEqual(len(whisper_variants), 9)
        self.assertGreaterEqual(len(retrieval_variants), 9)

    def test_default_workload_manifests_validate_against_registry_and_catalog(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        manifests = build_default_workload_manifests()

        self.assertEqual({manifest.workload_id for manifest in manifests}, {
            "vlm_one_shot",
            "voice_assistant",
            "multimodal_rag",
        })
        for manifest in manifests:
            manifest.validate(registry=registry, catalog=catalog)

    def test_live_scheduler_candidate_suite_and_exclusions_are_explicit(self):
        suite = build_live_scheduler_candidate_manifests()
        exclusions = build_live_scheduler_exclusions()

        self.assertEqual(
            {manifest.manifest_id for manifest in suite["vlm_one_shot"]},
            {"vlm-one-shot-cpu-small", "vlm-one-shot-npu-small"},
        )
        self.assertEqual(
            {manifest.manifest_id for manifest in suite["voice_assistant"]},
            {
                "voice-assistant-cpu-small",
                "voice-assistant-cpu-large",
                "voice-assistant-hybrid-small",
                "voice-assistant-npu-small",
                "voice-assistant-npu-large",
            },
        )
        self.assertEqual(
            {manifest.manifest_id for manifest in suite["multimodal_rag"]},
            {"multimodal-rag-mixed-gpu", "multimodal-rag-mixed-cpu", "multimodal-rag-large"},
        )
        self.assertIn("multimodal-rag-cpu", {row["manifest_id"] for row in exclusions["multimodal_rag"]})
        self.assertEqual(exclusions["voice_assistant"], ())

    def test_quality_bounded_candidate_manifests_exclude_known_invalid_manifests(self):
        bounded = build_quality_bounded_candidate_manifests()

        self.assertEqual(
            {manifest.manifest_id for manifest in bounded["voice_assistant"]},
            {
                "voice-assistant-cpu-small",
                "voice-assistant-cpu-large",
                "voice-assistant-hybrid-small",
                "voice-assistant-npu-small",
                "voice-assistant-npu-large",
            },
        )
        self.assertEqual(
            {manifest.manifest_id for manifest in bounded["multimodal_rag"]},
            {"multimodal-rag-mixed-gpu", "multimodal-rag-mixed-cpu", "multimodal-rag-large"},
        )

    def test_manifest_validation_rejects_unsupported_backend(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        manifest = BenchmarkRunManifest(
            manifest_id="bad-manifest",
            workload_id="vlm_one_shot",
            stages=(
                StageExecutionSpec(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                ),
                StageExecutionSpec(
                    stage_id="embeddinggemma.npu",
                    variant_id="embedding.topk4.rerank0.chunk256",
                ),
            ),
        )

        with self.assertRaisesRegex(ValueError, "not found in stage registry"):
            manifest.validate(registry=registry, catalog=catalog)

    def test_simulator_and_scheduler_choose_feasible_candidate(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.cpu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="cpu",
                    latency_ms=420.0,
                    peak_memory_mb=1200.0,
                    transfer_mb=32.0,
                    quality_score=0.91,
                ),
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="npu",
                    latency_ms=250.0,
                    peak_memory_mb=980.0,
                    transfer_mb=24.0,
                    quality_score=0.90,
                ),
                CalibrationSample(
                    stage_id="gemma270.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=180.0,
                    peak_memory_mb=820.0,
                    transfer_mb=2.0,
                    quality_score=0.86,
                ),
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=120.0,
                    peak_memory_mb=760.0,
                    transfer_mb=4.0,
                    quality_score=0.85,
                ),
                CalibrationSample(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                    backend="cpu",
                    latency_ms=320.0,
                    peak_memory_mb=410.0,
                    transfer_mb=1.5,
                    quality_score=0.88,
                ),
            ]
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                ),
                StageExecutionSpec(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                ),
            ),
        )
        manifest.validate(registry=registry, catalog=catalog)
        scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=0,
                thermal_headroom=0.8,
                hot_stage_ids=("gemma270.npu",),
            ),
        )

        self.assertEqual(decision.selected_manifest_id, "voice-assistant")
        self.assertGreater(decision.estimate.total_latency_ms, 0.0)
        self.assertGreater(decision.score, 0.0)
        self.assertTrue(decision.estimate.fully_calibrated)
        self.assertIsNone(decision.fallback_reason)

    def test_scheduler_prefers_fully_calibrated_manifest_when_available(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.cpu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="cpu",
                    latency_ms=1500.0,
                    peak_memory_mb=1500.0,
                    transfer_mb=32.0,
                    quality_score=0.90,
                    source="unit-calibrated-fastvlm",
                ),
            ]
        )
        scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)
        calibrated = BenchmarkRunManifest(
            manifest_id="calibrated",
            workload_id="vlm_one_shot",
            stages=(
                StageExecutionSpec(
                    stage_id="fastvlm.cpu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                ),
            ),
        )
        uncalibrated = BenchmarkRunManifest(
            manifest_id="uncalibrated",
            workload_id="vlm_one_shot",
            stages=(
                StageExecutionSpec(
                    stage_id="embeddinggemma.gpu",
                    variant_id="embedding.topk8.rerank4.chunk256",
                ),
            ),
        )

        decision = scheduler.choose(
            manifests=[uncalibrated, calibrated],
            runtime_state=RuntimeStateSnapshot(),
        )

        self.assertEqual(decision.selected_manifest_id, "calibrated")
        self.assertTrue(decision.estimate.fully_calibrated)
        self.assertIsNone(decision.fallback_reason)

    def test_before_after_comparison_reports_speedup(self):
        comparison = build_before_after_comparison(
            baseline={
                "label": "baseline",
                "total_latency_ms": 1200.0,
                "peak_memory_mb": 1600.0,
                "quality_score": 0.90,
                "failure_count": 0,
            },
            candidate={
                "label": "optimized",
                "total_latency_ms": 900.0,
                "peak_memory_mb": 1400.0,
                "quality_score": 0.89,
                "failure_count": 0,
            },
        )

        self.assertAlmostEqual(comparison["latency_speedup"], 1200.0 / 900.0)
        self.assertEqual(comparison["baseline_label"], "baseline")
        self.assertEqual(comparison["candidate_label"], "optimized")

    def test_fastvlm_variant_proxy_samples_scale_stage_latency(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id=DEFAULT_CALIBRATION_VARIANT_ID,
                    backend="npu",
                    latency_ms=300.0,
                    peak_memory_mb=1000.0,
                    transfer_mb=24.0,
                    quality_score=0.90,
                    source="stage-default",
                ),
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="npu",
                    measurement_kind="ttft_ms",
                    latency_ms=100.0,
                    source="proxy-96",
                ),
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens256.frames1",
                    backend="npu",
                    measurement_kind="ttft_ms",
                    latency_ms=250.0,
                    source="proxy-256",
                ),
            ]
        )

        estimate = simulator.estimate_stage(
            stage=registry["fastvlm.npu"],
            variant=catalog.get("fastvlm.img512.tokens256.frames1"),
            runtime_state=RuntimeStateSnapshot(
                queue_depth=0,
                thermal_headroom=1.0,
                hot_stage_ids=("fastvlm.npu",),
            ),
        )

        self.assertAlmostEqual(estimate.latency_ms, 750.0, places=3)
        self.assertEqual(estimate.calibration_source, "stage-default|proxy:proxy-256")

    def test_repo_measured_scheduler_prefers_cpu_for_cold_vlm_live_suite(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        context = build_repo_measured_context(REPO_ROOT)
        simulator = HybridSimulator()
        simulator.fit(context.calibration_samples)
        scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)

        decision = scheduler.choose(
            manifests=build_live_scheduler_candidate_manifests()["vlm_one_shot"],
            runtime_state=RuntimeStateSnapshot(queue_depth=1, thermal_headroom=0.8, hot_stage_ids=()),
        )

        self.assertEqual(decision.selected_manifest_id, "vlm-one-shot-cpu-small")

    def test_repo_measured_scheduler_still_prefers_cpu_for_hot_vlm_live_suite(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        context = build_repo_measured_context(REPO_ROOT)
        simulator = HybridSimulator()
        simulator.fit(context.calibration_samples)
        scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)

        decision = scheduler.choose(
            manifests=build_live_scheduler_candidate_manifests()["vlm_one_shot"],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                hot_stage_ids=("fastvlm.npu",),
            ),
        )

        self.assertEqual(decision.selected_manifest_id, "vlm-one-shot-cpu-small")


if __name__ == "__main__":
    unittest.main()
