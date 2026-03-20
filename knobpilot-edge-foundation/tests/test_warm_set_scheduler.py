import pathlib
import sys
import tempfile
import unittest
from unittest import mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_scheduler_streams import StreamPolicy, StreamRequest, evaluate_live_scheduler_stream
from executor.device_workloads import DeviceStageResult, DeviceWorkloadResult
from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot, StageExecutionSpec, WarmStageState
from scheduler.planner import (
    CurveBank,
    ResidentSetCacheScheduler,
    SchedulerDecision,
    StreamValidationBank,
    SupportAwareScheduler,
)
from scheduler.profile_gate import PhaseOwnershipBank
from simulator.model import CalibrationSample, PlanEstimate, HybridSimulator
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


class WarmSetSchedulerTest(unittest.TestCase):
    def test_runtime_state_derives_hot_stage_ids_from_warm_stage_states(self):
        runtime_state = RuntimeStateSnapshot(
            hot_stage_ids=(),
            warm_stage_states=(
                WarmStageState(stage_id="gemma1b.cpu", warm_state="warm_cache"),
                WarmStageState(stage_id="fastvlm.npu", warm_state="warm_resident"),
                WarmStageState(stage_id="embeddinggemma.cpu", warm_state="cold_cache"),
            ),
        )

        self.assertEqual(
            runtime_state.effective_hot_stage_ids(),
            ("gemma1b.cpu", "fastvlm.npu"),
        )
        self.assertEqual(runtime_state.warm_state_for("embeddinggemma.cpu"), "cold_cache")
        self.assertEqual(runtime_state.warm_state_for("missing.stage"), "cold_start")

    def test_runtime_state_advances_warm_stage_age_and_clears_on_reset(self):
        runtime_state = RuntimeStateSnapshot(
            warm_stage_states=(
                WarmStageState(stage_id="gemma1b.cpu", warm_state="warm_resident", residency_age_ms=25.0),
                WarmStageState(stage_id="fastvlm.npu", warm_state="warm_resident", residency_age_ms=10.0),
            )
        )

        advanced = runtime_state.advance_warm_stage_states(
            elapsed_ms=50.0,
            newly_warmed_stage_ids=("fastvlm.npu",),
        )

        advanced_by_id = {stage.stage_id: stage for stage in advanced}
        self.assertAlmostEqual(advanced_by_id["gemma1b.cpu"].residency_age_ms, 75.0)
        self.assertAlmostEqual(advanced_by_id["fastvlm.npu"].residency_age_ms, 0.0)

        cleared = runtime_state.advance_warm_stage_states(
            elapsed_ms=50.0,
            newly_warmed_stage_ids=("fastvlm.npu",),
            reset=True,
        )
        self.assertEqual(cleared, ())

    def test_scheduler_plans_preload_for_upcoming_hot_stage(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="npu",
                    latency_ms=300.0,
                    peak_memory_mb=900.0,
                    transfer_mb=12.0,
                    quality_score=0.92,
                    source="unit-fastvlm",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=1800.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.90,
                    cold_load_penalty_ms=1200.0,
                    source="unit-gemma1b",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=900.0,
                    source="unit-gemma1b-warm",
                ),
            ]
        )
        scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-npu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=("gemma1b.cpu",),
                memory_headroom_mb=2048.0,
                bounded_slack_ms=50.0,
            ),
        )

        self.assertEqual(decision.selected_manifest_id, "vlm-one-shot-npu-small")
        self.assertIn("gemma1b.cpu", decision.planned_preloads)
        self.assertIn("fastvlm.npu", decision.predicted_warm_stage_ids_after)
        self.assertIn("gemma1b.cpu", decision.predicted_warm_stage_ids_after)

    def test_resident_scheduler_prunes_preload_when_queue_repeats_same_workload(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="whisper.npu",
                    variant_id="whisper.chunk1.overlap_small",
                    backend="npu",
                    latency_ms=220.0,
                    peak_memory_mb=180.0,
                    transfer_mb=1.5,
                    quality_score=0.94,
                    cold_load_penalty_ms=900.0,
                    source="unit-whisper-npu",
                ),
                CalibrationSample(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                    backend="cpu",
                    latency_ms=480.0,
                    peak_memory_mb=250.0,
                    transfer_mb=2.0,
                    quality_score=0.90,
                    source="unit-whisper-cpu",
                ),
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=360.0,
                    peak_memory_mb=520.0,
                    transfer_mb=4.0,
                    quality_score=0.91,
                    source="unit-gemma270-npu",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-hybrid-small",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        baseline_decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=("whisper.npu",),
                memory_headroom_mb=4096.0,
                bounded_slack_ms=50.0,
            ),
        )
        repeat_decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=("whisper.npu",),
                queue_workload_ids=("voice_assistant",),
                memory_headroom_mb=4096.0,
                bounded_slack_ms=50.0,
            ),
        )

        self.assertEqual(baseline_decision.selected_manifest_id, "voice-assistant-hybrid-small")
        self.assertIn("whisper.npu", baseline_decision.planned_preloads)
        self.assertEqual(repeat_decision.planned_preloads, ())
        self.assertGreater(
            len(baseline_decision.planned_preloads),
            len(repeat_decision.planned_preloads),
        )

    def test_resident_scheduler_disables_preload_under_pressure(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="npu",
                    latency_ms=300.0,
                    peak_memory_mb=900.0,
                    transfer_mb=12.0,
                    quality_score=0.92,
                    cold_load_penalty_ms=1100.0,
                    source="unit-fastvlm",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=1800.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.90,
                    cold_load_penalty_ms=1200.0,
                    source="unit-gemma1b",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=900.0,
                    source="unit-gemma1b-warm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-npu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=4,
                thermal_headroom=0.3,
                upcoming_stage_ids=("gemma1b.cpu",),
                memory_headroom_mb=2048.0,
                bounded_slack_ms=50.0,
            ),
        )

        self.assertEqual(decision.selected_manifest_id, "vlm-one-shot-npu-small")
        self.assertEqual(decision.planned_preloads, ())

    def test_resident_scheduler_honors_policy_metadata_preload_queue_gate(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="npu",
                    latency_ms=300.0,
                    peak_memory_mb=900.0,
                    transfer_mb=12.0,
                    quality_score=0.92,
                    cold_load_penalty_ms=1100.0,
                    source="unit-fastvlm",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=1800.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.90,
                    cold_load_penalty_ms=1200.0,
                    source="unit-gemma1b",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=900.0,
                    source="unit-gemma1b-warm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-npu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=("gemma1b.cpu",),
                memory_headroom_mb=2048.0,
                bounded_slack_ms=50.0,
            ),
            policy_metadata={
                "preload_min_queue_depth": 2,
            },
        )

        self.assertEqual(decision.selected_manifest_id, "vlm-one-shot-npu-small")
        self.assertEqual(decision.planned_preloads, ())

    def test_resident_scheduler_emits_lease_actions_for_warm_state_age(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                    backend="cpu",
                    latency_ms=480.0,
                    peak_memory_mb=250.0,
                    transfer_mb=2.0,
                    quality_score=0.90,
                    cold_load_penalty_ms=120.0,
                    source="unit-whisper",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=1200.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.91,
                    cold_load_penalty_ms=700.0,
                    source="unit-gemma1b",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=650.0,
                    source="unit-gemma1b-warm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-gemma1b-cpu",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        hold_decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=0,
                thermal_headroom=1.0,
                memory_headroom_mb=2048.0,
                bounded_slack_ms=50.0,
                upcoming_stage_ids=("gemma1b.cpu",),
                warm_stage_states=(
                    WarmStageState(stage_id="gemma1b.cpu", warm_state="warm_resident", residency_age_ms=12.0),
                ),
            ),
        )
        hold_lease = hold_decision.selected_manifest_metadata["resident_decisions"]["gemma1b.cpu"]
        self.assertEqual(hold_lease["lease_action"], "hold")
        self.assertTrue(hold_lease["keep_resident"])

        evict_decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=4,
                thermal_headroom=0.35,
                resident_memory_mb=1800.0,
                memory_headroom_mb=1500.0,
                bounded_slack_ms=5.0,
                upcoming_stage_ids=(),
                warm_stage_states=(
                    WarmStageState(stage_id="gemma1b.cpu", warm_state="warm_resident", residency_age_ms=400.0),
                ),
            ),
        )
        evict_lease = evict_decision.selected_manifest_metadata["resident_decisions"]["gemma1b.cpu"]
        self.assertEqual(evict_lease["lease_action"], "evict")
        self.assertFalse(evict_lease["keep_resident"])

    def test_stream_report_surfaces_planned_preloads_and_predicted_warm_set(self):
        candidates = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-npu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
                )
            ],
            "voice_assistant": [
                BenchmarkRunManifest(
                    manifest_id="voice-assistant-gemma1b-cpu",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ],
        }
        requests = (
            StreamRequest(step_id="step-001", workload_id="vlm_one_shot", queue_depth=1),
            StreamRequest(step_id="step-002", workload_id="voice_assistant", queue_depth=1),
        )
        policies = (
            StreamPolicy(
                policy_id="scheduler_cache_aware",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
            ),
        )
        scheduler = mock.Mock(
            choose=mock.Mock(
                return_value=SchedulerDecision(
                    selected_manifest_id="vlm-one-shot-npu-small",
                    score=15.0,
                    estimate=PlanEstimate(
                        total_latency_ms=300.0,
                        peak_memory_mb=900.0,
                        total_transfer_mb=12.0,
                        quality_score=0.92,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-npu-small", 15.0),),
                    planned_preloads=("gemma1b.cpu",),
                    planned_evictions=(),
                    predicted_warm_stage_ids_after=("fastvlm.npu", "gemma1b.cpu"),
                    selected_bundle_kind="serial_with_preload",
                )
            )
        )

        def run_manifest_pipeline(manifest, **_):
            return DeviceWorkloadResult(
                workload_id="vlm_one_shot",
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=320.0,
                output_text="caption",
                stages=(
                    DeviceStageResult(
                        stage_id="fastvlm.npu",
                        status="pass",
                        backend="npu",
                        latency_ms=320.0,
                        response_text="caption",
                        log_path="/tmp/unit.log",
                        metadata={},
                    ),
                ),
                metadata={
                    "primary_stage_ids": ["fastvlm.npu"],
                    "warm_preserved_stage_ids": ["fastvlm.npu"],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests[:1],
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        step = report["policies"][0]["steps"][0]
        self.assertEqual(step["planned_preloads"], ["gemma1b.cpu"])
        self.assertEqual(step["selected_bundle_kind"], "serial_with_preload")
        self.assertEqual(
            step["predicted_warm_stage_ids_after"],
            ["fastvlm.npu", "gemma1b.cpu"],
        )

    def test_resident_scheduler_emits_data_driven_cpu_tuning(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=1800.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.90,
                    cold_load_penalty_ms=1200.0,
                    source="unit-gemma1b",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=900.0,
                    source="unit-gemma1b-warm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                cpu_thread_speedups_by_stage={"gemma1b.cpu": {1: 1.0, 8: 3.746}},
                cpu_cache_speedups_by_stage={"gemma1b.cpu": {"nocache": 1.0, "warm_cache": 8.389}},
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="gemma1b-cpu-unit",
            workload_id="unit_workload",
            stages=(StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=2,
                thermal_headroom=0.8,
                upcoming_stage_ids=("gemma1b.cpu",),
                queue_workload_ids=("unit_workload",),
                resident_memory_mb=0.0,
                memory_headroom_mb=4096.0,
                bounded_slack_ms=50.0,
            ),
        )

        stage_tuning = decision.selected_manifest_metadata["stage_tuning"]["gemma1b.cpu"]
        resident_decision = decision.selected_manifest_metadata["resident_decisions"]["gemma1b.cpu"]
        self.assertEqual(stage_tuning["num_cpu_threads"], 8)
        self.assertEqual(stage_tuning["selected_cache_state"], "warm_cache")
        self.assertIn("/data/local/tmp/knobpilot_cache/gemma1b_cpu", stage_tuning["cache_dir"])
        self.assertTrue(resident_decision["keep_resident"])
        self.assertEqual(decision.planned_evictions, ())

    def test_resident_scheduler_emits_data_driven_vtcm_tuning(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=55.0,
                    peak_memory_mb=420.0,
                    transfer_mb=2.0,
                    quality_score=0.91,
                    cold_load_penalty_ms=12.0,
                    source="unit-gemma270-npu",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                npu_vtcm_speedups_by_stage={"gemma270.npu": {0: 1.0, 8: 1.285}},
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="gemma270-npu-unit",
            workload_id="unit_workload",
            stages=(StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                memory_headroom_mb=2048.0,
            ),
        )

        stage_tuning = decision.selected_manifest_metadata["stage_tuning"]["gemma270.npu"]
        self.assertEqual(stage_tuning["selected_vtcm_size_mb"], 8)
        self.assertEqual(
            stage_tuning["env_exports"]["LITERT_LM_QNN_VTCM_SIZE_MB"],
            "8",
        )

    def test_resident_scheduler_emits_data_driven_npu_htp_vtcm_combo_tuning(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=311.682,
                    peak_memory_mb=420.0,
                    transfer_mb=2.0,
                    quality_score=0.91,
                    cold_load_penalty_ms=12.0,
                    source="unit-gemma270-npu",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                npu_htp_vtcm_combo_speedups_by_stage={
                    "gemma270.npu": {
                        ("default", 0): 1.0,
                        ("burst", 0): 6.30182575466548,
                    }
                },
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="gemma270-npu-unit",
            workload_id="unit_workload",
            stages=(StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                memory_headroom_mb=2048.0,
            ),
        )

        stage_tuning = decision.selected_manifest_metadata["stage_tuning"]["gemma270.npu"]
        self.assertEqual(stage_tuning["selected_htp_mode"], "burst")
        self.assertEqual(stage_tuning["selected_vtcm_size_mb"], 0)
        self.assertEqual(
            stage_tuning["env_exports"]["LITERT_LM_QNN_HTP_PERFORMANCE_MODE"],
            "burst",
        )
        self.assertEqual(
            stage_tuning["env_exports"]["LITERT_LM_QNN_VTCM_SIZE_MB"],
            "0",
        )
        self.assertEqual(stage_tuning["selected_profile_family_id"], "measured_npu_htp_vtcm_combo")

    def test_resident_scheduler_emits_explicit_gemma1b_combo_control_even_when_surface_is_flat(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                    backend="cpu",
                    latency_ms=180.0,
                    peak_memory_mb=120.0,
                    transfer_mb=1.0,
                    quality_score=0.95,
                    cold_load_penalty_ms=20.0,
                    source="unit-whisper",
                ),
                CalibrationSample(
                    stage_id="gemma1b.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=59.531,
                    peak_memory_mb=820.0,
                    transfer_mb=5.0,
                    quality_score=0.92,
                    cold_load_penalty_ms=10.0,
                    source="unit-gemma1b-npu",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                npu_htp_vtcm_combo_speedups_by_stage={
                    "gemma1b.npu": {
                        ("burst", 0): 1.0,
                        ("burst", 8): 0.99,
                    }
                },
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-npu-large",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma1b.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=2,
                thermal_headroom=0.8,
                upcoming_stage_ids=("gemma1b.npu",),
                queue_workload_ids=("voice_assistant",),
                memory_headroom_mb=2048.0,
            ),
        )

        stage_tuning = decision.selected_manifest_metadata["stage_tuning"]["gemma1b.npu"]
        large_control = decision.selected_manifest_metadata["large_workload_control"]
        self.assertEqual(stage_tuning["selected_htp_mode"], "burst")
        self.assertEqual(stage_tuning["selected_vtcm_size_mb"], 0)
        self.assertEqual(stage_tuning["selected_npu_combo_speedup"], 1.0)
        self.assertEqual(stage_tuning["selected_combo_surface_status"], "flat")
        self.assertEqual(stage_tuning["selected_profile_family_id"], "measured_npu_htp_vtcm_combo")
        self.assertEqual(large_control["response_stage_id"], "gemma1b.npu")
        self.assertTrue(large_control["npu_combo_active"])
        self.assertEqual(large_control["selected_htp_mode"], "burst")
        self.assertEqual(large_control["selected_vtcm_size_mb"], 0)

    def test_resident_scheduler_eviction_reacts_to_memory_headroom(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=1800.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.90,
                    cold_load_penalty_ms=1200.0,
                    source="unit-gemma1b",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=900.0,
                    source="unit-gemma1b-warm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                cpu_thread_speedups_by_stage={"gemma1b.cpu": {1: 1.0, 8: 3.746}},
                cpu_cache_speedups_by_stage={"gemma1b.cpu": {"nocache": 1.0, "warm_cache": 8.389}},
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="gemma1b-cpu-unit",
            workload_id="unit_workload",
            stages=(StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=(),
                queue_workload_ids=(),
                resident_memory_mb=0.0,
                memory_headroom_mb=64.0,
            ),
        )

        resident_decision = decision.selected_manifest_metadata["resident_decisions"]["gemma1b.cpu"]
        self.assertFalse(resident_decision["keep_resident"])
        self.assertEqual(decision.planned_evictions, ("gemma1b.cpu",))

    def test_resident_scheduler_only_values_executor_preservable_stages(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                    backend="cpu",
                    latency_ms=600.0,
                    peak_memory_mb=128.0,
                    transfer_mb=1.0,
                    quality_score=0.9,
                    cold_load_penalty_ms=247.0,
                    source="unit-whisper",
                ),
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=55.0,
                    peak_memory_mb=420.0,
                    transfer_mb=2.0,
                    quality_score=0.91,
                    cold_load_penalty_ms=12.0,
                    source="unit-gemma270-npu",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                npu_vtcm_speedups_by_stage={"gemma270.npu": {0: 1.0, 8: 1.0937}},
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-hybrid-small",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=("whisper.cpu", "gemma270.npu"),
                resident_memory_mb=0.0,
                memory_headroom_mb=2048.0,
            ),
        )

        resident_decisions = decision.selected_manifest_metadata["resident_decisions"]
        self.assertEqual(resident_decisions["whisper.cpu"]["future_cache_benefit_ms"], 0.0)
        self.assertFalse(resident_decisions["whisper.cpu"]["keep_resident"])

    def test_resident_scheduler_uses_queue_repeat_horizon_for_future_cache_value(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=1800.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.90,
                    cold_load_penalty_ms=1200.0,
                    source="unit-gemma1b",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=900.0,
                    source="unit-gemma1b-warm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-gemma1b-cpu",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        baseline = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                memory_headroom_mb=2048.0,
                bounded_slack_ms=50.0,
                upcoming_stage_ids=(),
                queue_workload_ids=(),
                warm_stage_states=(
                    WarmStageState(stage_id="gemma1b.cpu", warm_state="warm_resident", residency_age_ms=20.0),
                ),
            ),
        )
        repeat_horizon = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                memory_headroom_mb=2048.0,
                bounded_slack_ms=50.0,
                upcoming_stage_ids=(),
                queue_workload_ids=("voice_assistant",),
                warm_stage_states=(
                    WarmStageState(stage_id="gemma1b.cpu", warm_state="warm_resident", residency_age_ms=20.0),
                ),
            ),
        )

        baseline_decision = baseline.selected_manifest_metadata["resident_decisions"]["gemma1b.cpu"]
        repeat_decision = repeat_horizon.selected_manifest_metadata["resident_decisions"]["gemma1b.cpu"]
        self.assertGreater(repeat_decision["future_cache_benefit_ms"], baseline_decision["future_cache_benefit_ms"])
        self.assertEqual(baseline_decision["queue_repeat_density"], 0.0)
        self.assertGreater(repeat_decision["queue_repeat_density"], baseline_decision["queue_repeat_density"])
        self.assertGreater(repeat_decision["queue_repeat_bonus_ms"], 0.0)

    def test_stream_validation_bank_blocks_unvalidated_fastvlm_cache_tuning(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.cpu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="cpu",
                    latency_ms=5000.0,
                    peak_memory_mb=900.0,
                    transfer_mb=4.0,
                    quality_score=0.9,
                    cold_load_penalty_ms=3000.0,
                    source="unit-fastvlm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                cpu_cache_speedups_by_stage={"fastvlm.cpu": {"nocache": 1.0, "warm_cache": 1.33}},
            ),
            stream_validation_bank=StreamValidationBank(
                allowed_tuning_by_workload_stage={
                    "voice_assistant": {"gemma270.npu": {"selected_vtcm_size_mb": 8}}
                }
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=("fastvlm.cpu",),
                resident_memory_mb=0.0,
                memory_headroom_mb=4096.0,
            ),
        )

        self.assertEqual(decision.selected_manifest_metadata["stage_tuning"], {})

    def test_stream_validation_bank_allows_validated_voice_vtcm_tuning(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=55.0,
                    peak_memory_mb=420.0,
                    transfer_mb=2.0,
                    quality_score=0.91,
                    cold_load_penalty_ms=12.0,
                    source="unit-gemma270-npu",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                npu_vtcm_speedups_by_stage={"gemma270.npu": {0: 1.0, 8: 1.0937}},
            ),
            stream_validation_bank=StreamValidationBank(
                allowed_tuning_by_workload_stage={
                    "voice_assistant": {"gemma270.npu": {"selected_vtcm_size_mb": 8}}
                }
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-hybrid-small",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(queue_depth=1, thermal_headroom=0.8, memory_headroom_mb=2048.0),
        )

        stage_tuning = decision.selected_manifest_metadata["stage_tuning"]["gemma270.npu"]
        self.assertEqual(stage_tuning["selected_vtcm_size_mb"], 8)

    def test_stream_validation_bank_disables_resident_preloads(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="npu",
                    latency_ms=300.0,
                    peak_memory_mb=900.0,
                    transfer_mb=12.0,
                    quality_score=0.92,
                    source="unit-fastvlm",
                ),
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=55.0,
                    peak_memory_mb=420.0,
                    transfer_mb=2.0,
                    quality_score=0.91,
                    cold_load_penalty_ms=12.0,
                    source="unit-gemma270",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(npu_vtcm_speedups_by_stage={"gemma270.npu": {0: 1.0, 8: 1.09}}),
            stream_validation_bank=StreamValidationBank(
                allowed_tuning_by_workload_stage={
                    "voice_assistant": {"gemma270.npu": {"selected_vtcm_size_mb": 8}}
                }
            ),
        )
        manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-hybrid-small",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )
        decision = scheduler.choose(
            manifests=[manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.8,
                upcoming_stage_ids=("whisper.cpu", "gemma270.npu"),
                memory_headroom_mb=2048.0,
            ),
        )

        self.assertEqual(decision.planned_preloads, ())

    def test_resident_scheduler_can_change_manifest_choice_based_on_objective(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="fastvlm.cpu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="cpu",
                    latency_ms=5200.0,
                    peak_memory_mb=900.0,
                    transfer_mb=4.0,
                    quality_score=0.92,
                    cold_load_penalty_ms=2600.0,
                    source="unit-fastvlm-cpu",
                ),
                CalibrationSample(
                    stage_id="fastvlm.npu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="npu",
                    latency_ms=5000.0,
                    peak_memory_mb=700.0,
                    transfer_mb=6.0,
                    quality_score=0.92,
                    cold_load_penalty_ms=100.0,
                    source="unit-fastvlm-npu",
                ),
                CalibrationSample(
                    stage_id="fastvlm.cpu",
                    variant_id="fastvlm.img512.tokens96.frames1",
                    backend="cpu",
                    measurement_kind="warm_stage_total_latency_ms",
                    latency_ms=1500.0,
                    source="unit-fastvlm-cpu-warm",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(
                cpu_cache_speedups_by_stage={"fastvlm.cpu": {"nocache": 1.0, "warm_cache": 3.466667}},
            ),
        )
        cpu_manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-cpu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
        )
        npu_manifest = BenchmarkRunManifest(
            manifest_id="vlm-one-shot-npu-small",
            workload_id="vlm_one_shot",
            stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
        )

        decision = scheduler.choose(
            manifests=[cpu_manifest, npu_manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=2,
                thermal_headroom=0.8,
                upcoming_stage_ids=("fastvlm.cpu",),
                queue_workload_ids=("vlm_one_shot",),
                resident_memory_mb=0.0,
                memory_headroom_mb=4096.0,
                bounded_slack_ms=50.0,
            ),
        )

        self.assertEqual(decision.selected_manifest_id, "vlm-one-shot-cpu-small")
        self.assertIn("fastvlm.cpu", decision.selected_manifest_metadata["stage_tuning"])

    def test_resident_scheduler_applies_phase_ownership_gate_for_workload_state(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        simulator = HybridSimulator()
        simulator.fit(
            [
                CalibrationSample(
                    stage_id="whisper.cpu",
                    variant_id="whisper.chunk1.overlap_small",
                    backend="cpu",
                    latency_ms=130.0,
                    peak_memory_mb=128.0,
                    transfer_mb=1.0,
                    quality_score=0.9,
                    source="unit-whisper-cpu",
                ),
                CalibrationSample(
                    stage_id="gemma1b.cpu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="cpu",
                    latency_ms=120.0,
                    peak_memory_mb=780.0,
                    transfer_mb=4.0,
                    quality_score=0.9,
                    source="unit-gemma1b-cpu",
                ),
                CalibrationSample(
                    stage_id="gemma270.npu",
                    variant_id="gemma.greedy.ctx1024.out32",
                    backend="npu",
                    latency_ms=420.0,
                    peak_memory_mb=420.0,
                    transfer_mb=2.0,
                    quality_score=0.9,
                    source="unit-gemma270-npu",
                ),
            ]
        )
        scheduler = ResidentSetCacheScheduler(
            registry=registry,
            catalog=catalog,
            simulator=simulator,
            curve_bank=CurveBank(),
            phase_ownership_bank=PhaseOwnershipBank(
                row_count=1,
                winner_backend_family_by_workload_state={
                    ("voice_assistant", "cold_cache"): "heterogeneous_cpu_npu"
                },
                winner_manifest_id_by_workload_state={
                    ("voice_assistant", "cold_cache"): "voice-assistant-hybrid-small"
                },
                ownership_class_by_workload_state={
                    ("voice_assistant", "cold_cache"): "heterogeneous"
                },
                headline_speedup_by_workload_state={
                    ("voice_assistant", "cold_cache"): 2.286133
                },
            ),
        )
        cpu_manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-cpu-small",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma1b.cpu", "gemma.greedy.ctx1024.out32"),
            ),
        )
        hybrid_manifest = BenchmarkRunManifest(
            manifest_id="voice-assistant-hybrid-small",
            workload_id="voice_assistant",
            stages=(
                StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
            ),
        )

        decision = scheduler.choose(
            manifests=[cpu_manifest, hybrid_manifest],
            runtime_state=RuntimeStateSnapshot(
                queue_depth=1,
                thermal_headroom=0.9,
                memory_headroom_mb=4096.0,
            ),
        )

        self.assertEqual(decision.selected_manifest_id, "voice-assistant-hybrid-small")
        self.assertEqual(
            decision.selected_manifest_metadata["phase_ownership_gate"]["winner_backend_family"],
            "heterogeneous_cpu_npu",
        )
        self.assertIn("voice-assistant-hybrid-small", decision.selected_manifest_metadata["phase_ownership_gate"]["matched_manifest_ids"])


if __name__ == "__main__":
    unittest.main()
