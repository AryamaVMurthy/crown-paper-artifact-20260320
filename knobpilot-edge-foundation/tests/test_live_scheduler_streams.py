import pathlib
import sys
import tempfile
import unittest
from unittest import mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_scheduler_streams import (
    InterleavedComparisonArm,
    StreamPolicy,
    StreamRequest,
    aggregate_live_scheduler_stream_reports,
    evaluate_live_scheduler_stream,
    run_interleaved_live_scheduler_stream_comparison,
    run_live_scheduler_stream_holdout,
)
from executor.device_workloads import DeviceStageResult, DeviceWorkloadResult
from executor.manifests import BenchmarkRunManifest, StageExecutionSpec
from scheduler.planner import SchedulerDecision
from simulator.model import PlanEstimate


class LiveSchedulerStreamsTest(unittest.TestCase):
    def test_scheduler_selected_manifest_metadata_is_applied(self):
        candidates = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-cpu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                )
            ],
        }
        requests = (StreamRequest(step_id="step-001", workload_id="vlm_one_shot"),)
        policies = (
            StreamPolicy(
                policy_id="resident_set",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
            ),
        )
        scheduler = mock.Mock(
            choose=mock.Mock(
                return_value=SchedulerDecision(
                    selected_manifest_id="vlm-one-shot-cpu-small",
                    score=-100.0,
                    estimate=PlanEstimate(
                        total_latency_ms=150.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=4.0,
                        quality_score=0.9,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-cpu-small", -100.0),),
                    selected_bundle_kind="resident_set",
                    selected_manifest_metadata={
                        "stage_tuning": {
                            "fastvlm.cpu": {
                                "cache_dir": "/data/local/tmp/knobpilot_cache/fastvlm_cpu",
                                "max_visual_tokens": 96,
                            }
                        }
                    },
                )
            )
        )

        def run_manifest_pipeline(manifest, **_):
            self.assertEqual(
                manifest.metadata["stage_tuning"]["fastvlm.cpu"]["cache_dir"],
                "/data/local/tmp/knobpilot_cache/fastvlm_cpu",
            )
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=150.0,
                output_text="caption",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        step = report["policies"][0]["steps"][0]
        self.assertEqual(
            step["selected_manifest_metadata"]["stage_tuning"]["fastvlm.cpu"]["max_visual_tokens"],
            96,
        )

    def test_scheduler_selected_manifest_metadata_surfaces_phase_ownership_gate(self):
        candidates = {
            "voice_assistant": [
                BenchmarkRunManifest(
                    manifest_id="voice-assistant-hybrid-small",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ],
        }
        requests = (StreamRequest(step_id="step-001", workload_id="voice_assistant"),)
        policies = (
            StreamPolicy(
                policy_id="resident_window",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
            ),
        )
        scheduler = mock.Mock(
            choose=mock.Mock(
                return_value=SchedulerDecision(
                    selected_manifest_id="voice-assistant-hybrid-small",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=600.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=8.0,
                        quality_score=0.92,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("voice-assistant-hybrid-small", 10.0),),
                    selected_bundle_kind="resident_set",
                    selected_manifest_metadata={
                        "phase_ownership_gate": {
                            "applied": True,
                            "state_regime": "cold_cache",
                            "winner_backend_family": "heterogeneous_cpu_npu",
                            "winner_manifest_id": "voice-assistant-hybrid-small",
                            "ownership_class": "heterogeneous",
                            "headline_speedup": 2.28613335409497,
                            "matched_manifest_ids": ["voice-assistant-hybrid-small"],
                        }
                    },
                )
            )
        )

        def run_manifest_pipeline(manifest, **_):
            self.assertEqual(
                manifest.metadata["phase_ownership_gate"]["winner_backend_family"],
                "heterogeneous_cpu_npu",
            )
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=600.0,
                output_text="ok",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        step = report["policies"][0]["steps"][0]
        self.assertEqual(
            step["selected_manifest_metadata"]["phase_ownership_gate"]["winner_backend_family"],
            "heterogeneous_cpu_npu",
        )

    def test_live_scheduler_streams_tracks_warm_state_age_progression(self):
        candidates = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-npu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
                )
            ],
        }
        requests = (
            StreamRequest(step_id="step-001", workload_id="vlm_one_shot", queue_depth=1),
            StreamRequest(step_id="step-002", workload_id="vlm_one_shot", queue_depth=1),
        )
        policies = (
            StreamPolicy(
                policy_id="resident_window",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
            ),
        )
        scheduler = mock.Mock(
            choose=mock.Mock(
                return_value=SchedulerDecision(
                    selected_manifest_id="vlm-one-shot-npu-small",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=250.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=4.0,
                        quality_score=0.92,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-npu-small", 10.0),),
                    planned_preloads=(),
                    planned_evictions=(),
                    predicted_warm_stage_ids_after=("fastvlm.npu",),
                    selected_bundle_kind="resident_set",
                )
            )
        )

        def run_manifest_pipeline(manifest, **_):
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=250.0,
                output_text="caption",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        steps = report["policies"][0]["steps"]
        self.assertEqual(steps[0]["effective_warm_stage_states_before"], [])
        second_before = steps[1]["effective_warm_stage_states_before"]
        self.assertEqual(second_before[0]["stage_id"], "fastvlm.npu")
        self.assertGreater(second_before[0]["residency_age_ms"], 0.0)

    def test_large_gemma1b_control_metadata_survives_into_stream_report(self):
        candidates = {
            "voice_assistant": [
                BenchmarkRunManifest(
                    manifest_id="voice-assistant-npu-large",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma1b.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ],
        }
        requests = (StreamRequest(step_id="step-001", workload_id="voice_assistant"),)
        policies = (
            StreamPolicy(
                policy_id="resident_window",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
            ),
        )
        scheduler = mock.Mock(
            choose=mock.Mock(
                return_value=SchedulerDecision(
                    selected_manifest_id="voice-assistant-npu-large",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=600.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=8.0,
                        quality_score=0.92,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("voice-assistant-npu-large", 10.0),),
                    selected_bundle_kind="resident_set",
                    selected_manifest_metadata={
                        "large_workload_control": {
                            "workload_class": "gemma1b_large_response",
                            "response_stage_id": "gemma1b.npu",
                            "lease_action": "hold",
                            "lease_margin_ms": 42.0,
                            "npu_combo_active": True,
                            "selected_htp_mode": "burst",
                            "selected_vtcm_size_mb": 0,
                        },
                    },
                )
            )
        )

        def run_manifest_pipeline(manifest, **_):
            self.assertEqual(
                manifest.metadata["large_workload_control"]["response_stage_id"],
                "gemma1b.npu",
            )
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=600.0,
                output_text="ok",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        step = report["policies"][0]["steps"][0]
        self.assertEqual(
            step["selected_manifest_metadata"]["large_workload_control"]["response_stage_id"],
            "gemma1b.npu",
        )
        self.assertTrue(
            step["selected_manifest_metadata"]["large_workload_control"]["npu_combo_active"]
        )

    def test_execute_preloads_runs_mapped_future_manifest(self):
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
                    manifest_id="voice-assistant-hybrid-small",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ],
        }
        requests = (
            StreamRequest(step_id="step-001", workload_id="vlm_one_shot"),
            StreamRequest(step_id="step-002", workload_id="voice_assistant"),
        )
        policies = (
            StreamPolicy(
                policy_id="warmset",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
                metadata={"execute_preloads": True},
            ),
        )
        def choose(manifests, runtime_state, **_):
            manifest_ids = {manifest.manifest_id for manifest in manifests}
            if manifest_ids == {"vlm-one-shot-npu-small"}:
                return SchedulerDecision(
                    selected_manifest_id="vlm-one-shot-npu-small",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=300.0,
                        peak_memory_mb=900.0,
                        total_transfer_mb=12.0,
                        quality_score=0.95,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-npu-small", 10.0),),
                    planned_preloads=("gemma270.npu",),
                    predicted_warm_stage_ids_after=("fastvlm.npu", "gemma270.npu"),
                    selected_bundle_kind="serial_with_preload",
                )
            return SchedulerDecision(
                selected_manifest_id="voice-assistant-hybrid-small",
                score=9.0,
                estimate=PlanEstimate(
                    total_latency_ms=600.0,
                    peak_memory_mb=700.0,
                    total_transfer_mb=8.0,
                    quality_score=0.92,
                    stage_estimates=(),
                    fully_calibrated=True,
                    uncalibrated_stage_ids=(),
                    evidence_sources=("unit",),
                ),
                ranking=(("voice-assistant-hybrid-small", 9.0),),
            )

        scheduler = mock.Mock(
            choose=mock.Mock(side_effect=choose),
            estimate_stage_warm_value_ms=mock.Mock(return_value=10000.0),
            simulator=mock.Mock(
                estimate_plan=mock.Mock(
                    return_value=PlanEstimate(
                        total_latency_ms=610.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=8.0,
                        quality_score=0.92,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    )
                )
            ),
            registry={},
            catalog=object(),
        )

        def run_manifest_pipeline(manifest, **_):
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=320.0,
                output_text="ok",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        preload_rows = [
            {
                "manifest_id": "voice-assistant-hybrid-small",
                "workload_id": "voice_assistant",
                "status": "pass",
                "total_latency_ms": 610.0,
                "primary_latency_ms": 610.0,
            }
        ]

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ), mock.patch(
            "eval.live_scheduler_streams.preload_manifests",
            return_value=preload_rows,
        ) as preload_mock:
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        step = report["policies"][0]["steps"][0]
        self.assertEqual(step["preload_results"], preload_rows)
        preload_call_manifests = preload_mock.call_args.kwargs["manifests"]
        self.assertEqual([manifest.manifest_id for manifest in preload_call_manifests], ["voice-assistant-hybrid-small"])

    def test_execute_preloads_prefers_predicted_future_selected_manifest(self):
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
                    manifest_id="voice-assistant-npu-small",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.npu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                ),
                BenchmarkRunManifest(
                    manifest_id="voice-assistant-hybrid-small",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                ),
            ],
        }
        requests = (
            StreamRequest(step_id="step-001", workload_id="vlm_one_shot"),
            StreamRequest(step_id="step-002", workload_id="voice_assistant"),
        )
        policies = (
            StreamPolicy(
                policy_id="warmset",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
                metadata={"execute_preloads": True},
            ),
        )

        def choose(manifests, runtime_state, **_):
            manifest_ids = {manifest.manifest_id for manifest in manifests}
            if manifest_ids == {"vlm-one-shot-npu-small"}:
                return SchedulerDecision(
                    selected_manifest_id="vlm-one-shot-npu-small",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=300.0,
                        peak_memory_mb=900.0,
                        total_transfer_mb=12.0,
                        quality_score=0.95,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-npu-small", 10.0),),
                    planned_preloads=("gemma270.npu",),
                    predicted_warm_stage_ids_after=("fastvlm.npu", "gemma270.npu"),
                    selected_bundle_kind="serial_with_preload",
                )
            return SchedulerDecision(
                selected_manifest_id="voice-assistant-hybrid-small",
                score=9.0,
                estimate=PlanEstimate(
                    total_latency_ms=600.0,
                    peak_memory_mb=700.0,
                    total_transfer_mb=8.0,
                    quality_score=0.92,
                    stage_estimates=(),
                    fully_calibrated=True,
                    uncalibrated_stage_ids=(),
                    evidence_sources=("unit",),
                ),
                ranking=(
                    ("voice-assistant-hybrid-small", 9.0),
                    ("voice-assistant-npu-small", 8.0),
                ),
            )

        scheduler = mock.Mock(
            choose=mock.Mock(side_effect=choose),
            estimate_stage_warm_value_ms=mock.Mock(return_value=10000.0),
            simulator=mock.Mock(
                estimate_plan=mock.Mock(
                    return_value=PlanEstimate(
                        total_latency_ms=600.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=8.0,
                        quality_score=0.92,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    )
                )
            ),
            registry={},
            catalog=object(),
        )

        def run_manifest_pipeline(manifest, **_):
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=320.0,
                output_text="ok",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ), mock.patch(
            "eval.live_scheduler_streams.preload_manifests",
            return_value=[],
        ) as preload_mock:
            evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        preload_call_manifests = preload_mock.call_args.kwargs["manifests"]
        self.assertEqual([manifest.manifest_id for manifest in preload_call_manifests], ["voice-assistant-hybrid-small"])

    def test_execute_preloads_fails_fast_when_stage_cannot_be_mapped(self):
        candidates = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-npu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
                )
            ]
        }
        requests = (StreamRequest(step_id="step-001", workload_id="vlm_one_shot"),)
        policies = (
            StreamPolicy(
                policy_id="warmset",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
                metadata={"execute_preloads": True},
            ),
        )
        scheduler = mock.Mock(
            choose=mock.Mock(
                return_value=SchedulerDecision(
                    selected_manifest_id="vlm-one-shot-npu-small",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=300.0,
                        peak_memory_mb=900.0,
                        total_transfer_mb=12.0,
                        quality_score=0.95,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-npu-small", 10.0),),
                    planned_preloads=("gemma270.npu",),
                    predicted_warm_stage_ids_after=("fastvlm.npu", "gemma270.npu"),
                    selected_bundle_kind="serial_with_preload",
                )
            )
        )

        def run_manifest_pipeline(manifest, **_):
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=320.0,
                output_text="ok",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        policy = report["policies"][0]
        self.assertEqual(policy["status"], "fail")
        self.assertIn("Could not map planned preload stage", policy["failure_reason"])

    def test_budgeted_preload_policy_skips_expensive_serialized_preload(self):
        candidates = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-cpu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                )
            ],
            "voice_assistant": [
                BenchmarkRunManifest(
                    manifest_id="voice-assistant-hybrid-small",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ],
        }
        requests = (
            StreamRequest(step_id="step-001", workload_id="vlm_one_shot"),
            StreamRequest(step_id="step-002", workload_id="voice_assistant"),
        )
        policies = (
            StreamPolicy(
                policy_id="warmset_budgeted",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
                metadata={
                    "execute_preloads": True,
                    "preload_cost_threshold_ratio": 0.5,
                    "preload_min_warm_value_ms": 500.0,
                },
            ),
        )

        def choose(manifests, runtime_state, **_):
            manifest_ids = {manifest.manifest_id for manifest in manifests}
            if manifest_ids == {"vlm-one-shot-cpu-small"}:
                return SchedulerDecision(
                    selected_manifest_id="vlm-one-shot-cpu-small",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=7900.0,
                        peak_memory_mb=900.0,
                        total_transfer_mb=12.0,
                        quality_score=0.95,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-cpu-small", 10.0),),
                    planned_preloads=("whisper.cpu",),
                    predicted_warm_stage_ids_after=("fastvlm.cpu", "whisper.cpu"),
                    selected_bundle_kind="serial_with_preload",
                )
            return SchedulerDecision(
                selected_manifest_id="voice-assistant-hybrid-small",
                score=9.0,
                estimate=PlanEstimate(
                    total_latency_ms=1300.0,
                    peak_memory_mb=700.0,
                    total_transfer_mb=8.0,
                    quality_score=0.92,
                    stage_estimates=(),
                    fully_calibrated=True,
                    uncalibrated_stage_ids=(),
                    evidence_sources=("unit",),
                ),
                ranking=(("voice-assistant-hybrid-small", 9.0),),
            )

        scheduler = mock.Mock(
            choose=mock.Mock(side_effect=choose),
            estimate_stage_warm_value_ms=mock.Mock(return_value=10.0),
            simulator=mock.Mock(
                estimate_plan=mock.Mock(
                    return_value=PlanEstimate(
                        total_latency_ms=1300.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=8.0,
                        quality_score=0.92,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    )
                )
            ),
            registry={},
            catalog=object(),
        )

        def run_manifest_pipeline(manifest, **_):
            return DeviceWorkloadResult(
                workload_id=manifest.workload_id,
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=320.0,
                output_text="ok",
                stages=(),
                metadata={
                    "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "warm_preserved_stage_ids": [stage.stage_id for stage in manifest.stages],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ), mock.patch(
            "eval.live_scheduler_streams.preload_manifests",
            return_value=[{"total_latency_ms": 1300.0}],
        ) as preload_mock:
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        step = report["policies"][0]["steps"][0]
        self.assertEqual(step["planned_preloads"], ["whisper.cpu"])
        self.assertEqual(step["executed_preloads"], [])
        self.assertEqual(step["skipped_preloads"], ["whisper.cpu", "gemma270.npu"])
        self.assertIn("below minimum", step["preload_skip_reason"])
        preload_mock.assert_not_called()

    def test_cache_aware_policy_updates_hot_stages_and_flips_later_choice(self):
        bounded_candidates = {
            "multimodal_rag": [
                BenchmarkRunManifest(
                    manifest_id="multimodal-rag-mixed-cpu",
                    workload_id="multimodal_rag",
                    stages=(
                        StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                        StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ],
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-cpu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                ),
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-npu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
                ),
            ],
        }

        requests = (
            StreamRequest(step_id="step-001", workload_id="multimodal_rag", queue_depth=1),
            StreamRequest(step_id="step-002", workload_id="vlm_one_shot", queue_depth=1),
        )
        policies = (
            StreamPolicy(
                policy_id="scheduler_cache_aware",
                selection_mode="scheduler",
                candidate_manifests=bounded_candidates,
                cache_aware=True,
            ),
            StreamPolicy(
                policy_id="scheduler_cache_oblivious",
                selection_mode="scheduler",
                candidate_manifests=bounded_candidates,
                cache_aware=False,
            ),
        )

        def choose(manifests, runtime_state, **_):
            manifest_ids = {manifest.manifest_id for manifest in manifests}
            if manifest_ids == {"multimodal-rag-mixed-cpu"}:
                return SchedulerDecision(
                    selected_manifest_id="multimodal-rag-mixed-cpu",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=1000.0,
                        peak_memory_mb=900.0,
                        total_transfer_mb=30.0,
                        quality_score=0.9,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("multimodal-rag-mixed-cpu", 10.0),),
                )
            if "fastvlm.npu" in runtime_state.hot_stage_ids:
                selected_manifest_id = "vlm-one-shot-npu-small"
                predicted_latency = 300.0
            else:
                selected_manifest_id = "vlm-one-shot-cpu-small"
                predicted_latency = 500.0
            return SchedulerDecision(
                selected_manifest_id=selected_manifest_id,
                score=20.0,
                estimate=PlanEstimate(
                    total_latency_ms=predicted_latency,
                    peak_memory_mb=700.0,
                    total_transfer_mb=12.0,
                    quality_score=0.95,
                    stage_estimates=(),
                    fully_calibrated=True,
                    uncalibrated_stage_ids=(),
                    evidence_sources=("unit",),
                ),
                ranking=(
                    ("vlm-one-shot-cpu-small", 18.0),
                    ("vlm-one-shot-npu-small", 17.0),
                ),
            )

        def run_manifest_pipeline(manifest, **_):
            if manifest.manifest_id == "multimodal-rag-mixed-cpu":
                return DeviceWorkloadResult(
                    workload_id="multimodal_rag",
                    manifest_id=manifest.manifest_id,
                    status="pass",
                    total_latency_ms=1200.0,
                    output_text="NPU",
                    stages=(),
                    metadata={
                        "primary_stage_ids": [
                            "fastvlm.npu",
                            "embeddinggemma.cpu",
                            "gemma270.npu",
                        ],
                        "semantic_pass": True,
                        "semantic_checks": [],
                    },
                )
            latency = 320.0 if manifest.manifest_id == "vlm-one-shot-npu-small" else 520.0
            stage_id = "fastvlm.npu" if "npu" in manifest.manifest_id else "fastvlm.cpu"
            return DeviceWorkloadResult(
                workload_id="vlm_one_shot",
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=latency,
                output_text="caption",
                stages=(
                    DeviceStageResult(
                        stage_id=stage_id,
                        status="pass",
                        backend="npu" if "npu" in stage_id else "cpu",
                        latency_ms=latency,
                        response_text="caption",
                        log_path="/tmp/unit.log",
                        metadata={},
                    ),
                ),
                metadata={
                    "primary_stage_ids": [stage_id],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        scheduler = mock.Mock(choose=mock.Mock(side_effect=choose))

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        cache_aware = next(row for row in report["policies"] if row["policy_id"] == "scheduler_cache_aware")
        cache_oblivious = next(
            row for row in report["policies"] if row["policy_id"] == "scheduler_cache_oblivious"
        )
        self.assertEqual(cache_aware["steps"][1]["selected_manifest_id"], "vlm-one-shot-npu-small")
        self.assertEqual(cache_oblivious["steps"][1]["selected_manifest_id"], "vlm-one-shot-cpu-small")
        self.assertEqual(
            cache_aware["steps"][0]["hot_stage_ids_after"],
            ["fastvlm.npu", "embeddinggemma.cpu", "gemma270.npu"],
        )
        self.assertEqual(cache_oblivious["steps"][1]["effective_hot_stage_ids_before"], [])

    def test_support_oblivious_failure_is_explicit_and_stops_policy(self):
        bounded_candidates = {
            "multimodal_rag": [
                BenchmarkRunManifest(
                    manifest_id="multimodal-rag-mixed-cpu",
                    workload_id="multimodal_rag",
                    stages=(
                        StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),
                        StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ]
        }
        full_candidates = {
            "multimodal_rag": [
                BenchmarkRunManifest(
                    manifest_id="multimodal-rag-cpu",
                    workload_id="multimodal_rag",
                    stages=(
                        StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),
                        StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                        StageExecutionSpec("gemma270.cpu", "gemma.greedy.ctx1024.out32"),
                    ),
                ),
                bounded_candidates["multimodal_rag"][0],
            ]
        }
        requests = (StreamRequest(step_id="step-001", workload_id="multimodal_rag"),)
        policies = (
            StreamPolicy(
                policy_id="support_aware",
                selection_mode="scheduler",
                candidate_manifests=bounded_candidates,
                cache_aware=True,
            ),
            StreamPolicy(
                policy_id="support_oblivious",
                selection_mode="scheduler",
                candidate_manifests=full_candidates,
                cache_aware=True,
            ),
        )

        def choose(manifests, runtime_state, **_):
            manifest_ids = {manifest.manifest_id for manifest in manifests}
            if "multimodal-rag-cpu" in manifest_ids:
                selected_manifest_id = "multimodal-rag-cpu"
            else:
                selected_manifest_id = "multimodal-rag-mixed-cpu"
            return SchedulerDecision(
                selected_manifest_id=selected_manifest_id,
                score=10.0,
                estimate=PlanEstimate(
                    total_latency_ms=1000.0,
                    peak_memory_mb=900.0,
                    total_transfer_mb=30.0,
                    quality_score=0.9,
                    stage_estimates=(),
                    fully_calibrated=True,
                    uncalibrated_stage_ids=(),
                    evidence_sources=("unit",),
                ),
                ranking=tuple((manifest.manifest_id, 10.0) for manifest in manifests),
            )

        def run_manifest_pipeline(manifest, **_):
            if manifest.manifest_id == "multimodal-rag-cpu":
                return DeviceWorkloadResult(
                    workload_id="multimodal_rag",
                    manifest_id=manifest.manifest_id,
                    status="fail",
                    total_latency_ms=7000.0,
                    output_text="",
                    stages=(),
                    metadata={
                        "primary_stage_ids": ["fastvlm.cpu", "embeddinggemma.cpu", "gemma270.cpu"],
                        "semantic_pass": False,
                        "semantic_checks": [],
                    },
                )
            return DeviceWorkloadResult(
                workload_id="multimodal_rag",
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=1200.0,
                output_text="NPU",
                stages=(),
                metadata={
                    "primary_stage_ids": ["fastvlm.npu", "embeddinggemma.cpu", "gemma270.npu"],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        scheduler = mock.Mock(choose=mock.Mock(side_effect=choose))

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        support_aware = next(row for row in report["policies"] if row["policy_id"] == "support_aware")
        support_oblivious = next(
            row for row in report["policies"] if row["policy_id"] == "support_oblivious"
        )
        self.assertEqual(support_aware["status"], "pass")
        self.assertEqual(support_oblivious["status"], "fail")
        self.assertEqual(support_oblivious["failed_step_id"], "step-001")
        self.assertIn("multimodal-rag-cpu", support_oblivious["failure_reason"])
        self.assertEqual(report["failing_policy_count"], 1)

    def test_step_oracle_and_regret_are_reported(self):
        candidates = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-cpu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                ),
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-npu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
                ),
            ]
        }
        requests = (StreamRequest(step_id="step-001", workload_id="vlm_one_shot"),)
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
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=450.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=10.0,
                        quality_score=0.95,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-npu-small", 10.0), ("vlm-one-shot-cpu-small", 9.0)),
                )
            )
        )

        def run_manifest_pipeline(manifest, **_):
            latency = 700.0 if manifest.manifest_id == "vlm-one-shot-npu-small" else 500.0
            return DeviceWorkloadResult(
                workload_id="vlm_one_shot",
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=latency,
                output_text="caption",
                stages=(),
                metadata={
                    "primary_stage_ids": ["fastvlm.npu" if "npu" in manifest.manifest_id else "fastvlm.cpu"],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=True,
            )

        step = report["policies"][0]["steps"][0]
        self.assertEqual(step["oracle_best_manifest_id"], "vlm-one-shot-cpu-small")
        self.assertAlmostEqual(step["oracle_best_latency_ms"], 500.0)
        self.assertAlmostEqual(step["regret_ms"], 200.0)
        self.assertAlmostEqual(step["prediction_error_ms"], 250.0)
        self.assertAlmostEqual(report["policies"][0]["total_regret_ms"], 200.0)

    def test_runtime_exception_becomes_explicit_policy_failure(self):
        candidates = {
            "multimodal_rag": [
                BenchmarkRunManifest(
                    manifest_id="multimodal-rag-cpu",
                    workload_id="multimodal_rag",
                    stages=(
                        StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),
                        StageExecutionSpec("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
                        StageExecutionSpec("gemma270.cpu", "gemma.greedy.ctx1024.out32"),
                    ),
                )
            ]
        }
        requests = (StreamRequest(step_id="step-001", workload_id="multimodal_rag"),)
        policies = (
            StreamPolicy(
                policy_id="support_oblivious",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
            ),
        )
        scheduler = mock.Mock(
            choose=mock.Mock(
                return_value=SchedulerDecision(
                    selected_manifest_id="multimodal-rag-cpu",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=7000.0,
                        peak_memory_mb=900.0,
                        total_transfer_mb=30.0,
                        quality_score=0.7,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("multimodal-rag-cpu", 10.0),),
                )
            )
        )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=RuntimeError("Command failed with rc=134: adb shell ..."),
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        policy = report["policies"][0]
        step = policy["steps"][0]
        self.assertEqual(policy["status"], "fail")
        self.assertIn("multimodal-rag-cpu", policy["failure_reason"])
        self.assertIn("rc=134", policy["failure_reason"])
        self.assertEqual(step["status"], "error")
        self.assertIn("Command failed with rc=134", step["error"])

    def test_warm_preserved_stage_ids_override_primary_stage_tracking(self):
        candidates = {
            "voice_assistant": [
                BenchmarkRunManifest(
                    manifest_id="voice-assistant-hybrid-small",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                ),
                BenchmarkRunManifest(
                    manifest_id="voice-assistant-npu-small",
                    workload_id="voice_assistant",
                    stages=(
                        StageExecutionSpec("whisper.npu", "whisper.chunk1.overlap_small"),
                        StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                    ),
                ),
            ]
        }
        requests = (
            StreamRequest(step_id="step-001", workload_id="voice_assistant"),
            StreamRequest(step_id="step-002", workload_id="voice_assistant"),
        )
        policies = (
            StreamPolicy(
                policy_id="scheduler_cache_aware",
                selection_mode="scheduler",
                candidate_manifests=candidates,
                cache_aware=True,
            ),
        )

        def choose(manifests, runtime_state, **_):
            if "whisper.npu" in runtime_state.hot_stage_ids:
                selected_manifest_id = "voice-assistant-npu-small"
                predicted_latency = 350.0
            else:
                selected_manifest_id = "voice-assistant-hybrid-small"
                predicted_latency = 650.0
            return SchedulerDecision(
                selected_manifest_id=selected_manifest_id,
                score=10.0,
                estimate=PlanEstimate(
                    total_latency_ms=predicted_latency,
                    peak_memory_mb=700.0,
                    total_transfer_mb=12.0,
                    quality_score=0.95,
                    stage_estimates=(),
                    fully_calibrated=True,
                    uncalibrated_stage_ids=(),
                    evidence_sources=("unit",),
                ),
                ranking=(
                    ("voice-assistant-hybrid-small", 9.0),
                    ("voice-assistant-npu-small", 8.0),
                ),
            )

        def run_manifest_pipeline(manifest, **_):
            if manifest.manifest_id == "voice-assistant-hybrid-small":
                return DeviceWorkloadResult(
                    workload_id="voice_assistant",
                    manifest_id=manifest.manifest_id,
                    status="pass",
                    total_latency_ms=700.0,
                    output_text="Yes",
                    stages=(),
                    metadata={
                        "primary_stage_ids": ["whisper.cpu", "gemma270.npu"],
                        "warm_preserved_stage_ids": ["gemma270.npu"],
                        "semantic_pass": True,
                        "semantic_checks": [],
                    },
                )
            return DeviceWorkloadResult(
                workload_id="voice_assistant",
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=400.0,
                output_text="Yes",
                stages=(),
                metadata={
                    "primary_stage_ids": ["whisper.npu", "gemma270.npu"],
                    "warm_preserved_stage_ids": ["gemma270.npu"],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        scheduler = mock.Mock(choose=mock.Mock(side_effect=choose))

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            report = evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        step_rows = report["policies"][0]["steps"]
        self.assertEqual(step_rows[0]["selected_manifest_id"], "voice-assistant-hybrid-small")
        self.assertEqual(step_rows[0]["hot_stage_ids_after"], ["gemma270.npu"])
        self.assertEqual(step_rows[1]["effective_hot_stage_ids_before"], ["gemma270.npu"])
        self.assertEqual(step_rows[1]["selected_manifest_id"], "voice-assistant-hybrid-small")

    def test_runtime_reset_stage_ids_are_forwarded_to_manifest_pipeline(self):
        candidates = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-cpu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                ),
            ]
        }
        requests = (
            StreamRequest(
                step_id="step-001",
                workload_id="vlm_one_shot",
                reset_hot_stage_ids=True,
                metadata={"runtime_reset_stage_ids": ["fastvlm.cpu", "fastvlm.npu"]},
            ),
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
                    selected_manifest_id="vlm-one-shot-cpu-small",
                    score=10.0,
                    estimate=PlanEstimate(
                        total_latency_ms=500.0,
                        peak_memory_mb=700.0,
                        total_transfer_mb=12.0,
                        quality_score=0.95,
                        stage_estimates=(),
                        fully_calibrated=True,
                        uncalibrated_stage_ids=(),
                        evidence_sources=("unit",),
                    ),
                    ranking=(("vlm-one-shot-cpu-small", 10.0),),
                )
            )
        )

        captured_reset_stage_ids: list[tuple[str, ...] | None] = []

        def run_manifest_pipeline(manifest, **kwargs):
            captured_reset_stage_ids.append(kwargs.get("runtime_reset_stage_ids"))
            return DeviceWorkloadResult(
                workload_id="vlm_one_shot",
                manifest_id=manifest.manifest_id,
                status="pass",
                total_latency_ms=500.0,
                output_text="caption",
                stages=(),
                metadata={
                    "primary_stage_ids": ["fastvlm.cpu"],
                    "warm_preserved_stage_ids": ["fastvlm.cpu"],
                    "semantic_pass": True,
                    "semantic_checks": [],
                },
            )

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.run_manifest_pipeline",
            side_effect=run_manifest_pipeline,
        ):
            evaluate_live_scheduler_stream(
                stream_requests=requests,
                policies=policies,
                output_dir=pathlib.Path(tmpdir),
                scheduler=scheduler,
                measure_step_oracle=False,
            )

        self.assertEqual(captured_reset_stage_ids, [("fastvlm.cpu", "fastvlm.npu")])

    def test_aggregate_live_scheduler_stream_reports_summarizes_runs(self):
        reports = [
            {
                "run_id": "run_001",
                "policies": [
                    {
                        "policy_id": "scheduler_support_cache_aware",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "unit",
                        "status": "fail",
                        "failed_step_id": "step-002",
                        "failure_reason": "boom",
                        "total_latency_ms": 0.0,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "vlm_one_shot",
                                "selected_manifest_id": "vlm-one-shot-cpu-small",
                                "oracle_best_manifest_id": "vlm-one-shot-cpu-small",
                                "status": "pass",
                                "measured_latency_ms": 5000.0,
                                "prediction_error_ms": 50.0,
                                "regret_ms": 0.0,
                            },
                            {
                                "step_id": "step-002",
                                "workload_id": "vlm_one_shot",
                                "selected_manifest_id": "vlm-one-shot-cpu-small",
                                "oracle_best_manifest_id": "vlm-one-shot-npu-small",
                                "status": "error",
                                "measured_latency_ms": 0.0,
                                "prediction_error_ms": None,
                                "regret_ms": None,
                                "error": "segfault",
                            },
                        ],
                    }
                ],
            },
            {
                "run_id": "run_002",
                "policies": [
                    {
                        "policy_id": "scheduler_support_cache_aware",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "unit",
                        "status": "pass",
                        "failed_step_id": None,
                        "failure_reason": None,
                        "total_latency_ms": 17000.0,
                        "total_regret_ms": 300.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "vlm_one_shot",
                                "selected_manifest_id": "vlm-one-shot-cpu-small",
                                "oracle_best_manifest_id": "vlm-one-shot-cpu-small",
                                "status": "pass",
                                "measured_latency_ms": 5100.0,
                                "prediction_error_ms": 40.0,
                                "regret_ms": 0.0,
                            },
                            {
                                "step_id": "step-002",
                                "workload_id": "vlm_one_shot",
                                "selected_manifest_id": "vlm-one-shot-cpu-small",
                                "oracle_best_manifest_id": "vlm-one-shot-npu-small",
                                "status": "pass",
                                "measured_latency_ms": 5600.0,
                                "prediction_error_ms": 70.0,
                                "regret_ms": 300.0,
                            },
                        ],
                    }
                ],
            },
        ]

        aggregated = aggregate_live_scheduler_stream_reports(reports)

        self.assertEqual(aggregated["status"], "fail")
        self.assertEqual(aggregated["repeat_count"], 2)
        self.assertEqual(aggregated["pass_count"], 1)
        self.assertEqual(aggregated["fail_count"], 1)
        policy = aggregated["policies"][0]
        self.assertEqual(policy["policy_id"], "scheduler_support_cache_aware")
        self.assertEqual(policy["pass_count"], 1)
        self.assertEqual(policy["fail_count"], 1)
        self.assertEqual(policy["oracle_flip_count"], 2)
        self.assertEqual(policy["oracle_observation_count"], 4)
        self.assertAlmostEqual(policy["oracle_flip_rate"], 0.5)
        step_rows = {row["step_id"]: row for row in policy["steps"]}
        self.assertEqual(step_rows["step-001"]["oracle_flip_count"], 0)
        self.assertEqual(step_rows["step-002"]["oracle_flip_count"], 2)
        self.assertEqual(step_rows["step-002"]["unique_errors"], ["segfault"])

    def test_run_live_scheduler_stream_holdout_runs_repeated_reports_with_cooldown(self):
        fake_reports = [
            {
                "status": "pass",
                "policy_count": 1,
                "failing_policy_count": 0,
                "stream_length": 1,
                "policies": [
                    {
                        "policy_id": "scheduler_support_cache_aware",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "unit",
                        "status": "pass",
                        "failed_step_id": None,
                        "failure_reason": None,
                        "total_latency_ms": 100.0,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "vlm_one_shot",
                                "selected_manifest_id": "vlm-one-shot-cpu-small",
                                "oracle_best_manifest_id": "vlm-one-shot-cpu-small",
                                "status": "pass",
                                "measured_latency_ms": 100.0,
                                "prediction_error_ms": 10.0,
                                "regret_ms": 0.0,
                                "hot_stage_ids_after": ["fastvlm.cpu"],
                            }
                        ],
                    }
                ],
            },
            {
                "status": "pass",
                "policy_count": 1,
                "failing_policy_count": 1,
                "stream_length": 1,
                "policies": [
                    {
                        "policy_id": "scheduler_support_cache_aware",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "unit",
                        "status": "fail",
                        "failed_step_id": "step-001",
                        "failure_reason": "boom",
                        "total_latency_ms": 0.0,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "vlm_one_shot",
                                "selected_manifest_id": "vlm-one-shot-cpu-small",
                                "oracle_best_manifest_id": "vlm-one-shot-npu-small",
                                "status": "error",
                                "measured_latency_ms": 0.0,
                                "prediction_error_ms": None,
                                "regret_ms": None,
                                "error": "boom",
                                "hot_stage_ids_after": [],
                            }
                        ],
                    }
                ],
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.evaluate_live_scheduler_stream",
            side_effect=fake_reports,
        ) as eval_mock, mock.patch(
            "eval.live_scheduler_streams.time.sleep",
        ) as sleep_mock:
            output_dir = pathlib.Path(tmpdir)
            aggregated = run_live_scheduler_stream_holdout(
                stream_requests=(StreamRequest(step_id="step-001", workload_id="vlm_one_shot"),),
                policies=(
                    StreamPolicy(
                        policy_id="scheduler_support_cache_aware",
                        selection_mode="scheduler",
                        candidate_manifests={},
                    ),
                ),
                output_dir=output_dir,
                repeat_count=2,
                cooldown_seconds=5.0,
                measure_step_oracle=False,
                scheduler=mock.Mock(),
            )
            self.assertEqual(eval_mock.call_count, 2)
            sleep_mock.assert_called_once_with(5.0)
            self.assertEqual(aggregated["repeat_count"], 2)
            self.assertEqual(aggregated["pass_count"], 1)
            self.assertEqual(aggregated["fail_count"], 1)
            self.assertTrue((output_dir / "holdout_report.json").is_file())
            self.assertTrue((output_dir / "holdout_report.md").is_file())

    def test_run_interleaved_live_scheduler_stream_comparison_alternates_order(self):
        fake_reports = [
            {
                "status": "pass",
                "policy_count": 1,
                "failing_policy_count": 0,
                "stream_length": 1,
                "policies": [
                    {
                        "policy_id": "guarded",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "guarded",
                        "status": "pass",
                        "failed_step_id": None,
                        "failure_reason": None,
                        "total_latency_ms": 101.0,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "voice_assistant",
                                "selected_manifest_id": "voice-assistant-hybrid-small",
                                "oracle_best_manifest_id": None,
                                "status": "pass",
                                "measured_latency_ms": 101.0,
                                "prediction_error_ms": 0.0,
                                "regret_ms": None,
                                "hot_stage_ids_after": ["gemma270.npu"],
                            }
                        ],
                    }
                ],
            },
            {
                "status": "pass",
                "policy_count": 1,
                "failing_policy_count": 0,
                "stream_length": 1,
                "policies": [
                    {
                        "policy_id": "legacy",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "legacy",
                        "status": "pass",
                        "failed_step_id": None,
                        "failure_reason": None,
                        "total_latency_ms": 102.0,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "voice_assistant",
                                "selected_manifest_id": "voice-assistant-hybrid-small",
                                "oracle_best_manifest_id": None,
                                "status": "pass",
                                "measured_latency_ms": 102.0,
                                "prediction_error_ms": 0.0,
                                "regret_ms": None,
                                "hot_stage_ids_after": ["gemma270.npu"],
                            }
                        ],
                    }
                ],
            },
            {
                "status": "pass",
                "policy_count": 1,
                "failing_policy_count": 0,
                "stream_length": 1,
                "policies": [
                    {
                        "policy_id": "legacy",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "legacy",
                        "status": "pass",
                        "failed_step_id": None,
                        "failure_reason": None,
                        "total_latency_ms": 103.0,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "voice_assistant",
                                "selected_manifest_id": "voice-assistant-hybrid-small",
                                "oracle_best_manifest_id": None,
                                "status": "pass",
                                "measured_latency_ms": 103.0,
                                "prediction_error_ms": 0.0,
                                "regret_ms": None,
                                "hot_stage_ids_after": ["gemma270.npu"],
                            }
                        ],
                    }
                ],
            },
            {
                "status": "pass",
                "policy_count": 1,
                "failing_policy_count": 0,
                "stream_length": 1,
                "policies": [
                    {
                        "policy_id": "guarded",
                        "selection_mode": "scheduler",
                        "cache_aware": True,
                        "description": "guarded",
                        "status": "pass",
                        "failed_step_id": None,
                        "failure_reason": None,
                        "total_latency_ms": 104.0,
                        "total_regret_ms": 0.0,
                        "steps": [
                            {
                                "step_id": "step-001",
                                "workload_id": "voice_assistant",
                                "selected_manifest_id": "voice-assistant-hybrid-small",
                                "oracle_best_manifest_id": None,
                                "status": "pass",
                                "measured_latency_ms": 104.0,
                                "prediction_error_ms": 0.0,
                                "regret_ms": None,
                                "hot_stage_ids_after": ["gemma270.npu"],
                            }
                        ],
                    }
                ],
            },
        ]
        guarded_scheduler = mock.Mock(name="guarded_scheduler")
        legacy_scheduler = mock.Mock(name="legacy_scheduler")
        candidate_manifests = {"voice_assistant": []}

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_streams.evaluate_live_scheduler_stream",
            side_effect=fake_reports,
        ) as eval_mock, mock.patch(
            "eval.live_scheduler_streams.time.sleep",
        ) as sleep_mock:
            output_dir = pathlib.Path(tmpdir)
            report = run_interleaved_live_scheduler_stream_comparison(
                stream_requests=(StreamRequest(step_id="step-001", workload_id="voice_assistant"),),
                arms=(
                    InterleavedComparisonArm(
                        arm_id="guarded",
                        policies=(
                            StreamPolicy(
                                policy_id="guarded",
                                selection_mode="scheduler",
                                candidate_manifests=candidate_manifests,
                            ),
                        ),
                        scheduler=guarded_scheduler,
                    ),
                    InterleavedComparisonArm(
                        arm_id="legacy",
                        policies=(
                            StreamPolicy(
                                policy_id="legacy",
                                selection_mode="scheduler",
                                candidate_manifests=candidate_manifests,
                            ),
                        ),
                        scheduler=legacy_scheduler,
                    ),
                ),
                output_dir=output_dir,
                repeat_count=2,
                cooldown_seconds=7.5,
                measure_step_oracle=False,
            )

            self.assertEqual(eval_mock.call_count, 4)
            observed_schedulers = [call.kwargs["scheduler"] for call in eval_mock.call_args_list]
            self.assertEqual(
                observed_schedulers,
                [guarded_scheduler, legacy_scheduler, legacy_scheduler, guarded_scheduler],
            )
            sleep_mock.assert_called_once_with(7.5)
            self.assertEqual(report["repeat_count"], 2)
            self.assertEqual(report["arms"][0]["arm_id"], "guarded")
            self.assertEqual(report["arms"][1]["arm_id"], "legacy")
            self.assertEqual(report["runs"][0]["order"], ["guarded", "legacy"])
            self.assertEqual(report["runs"][1]["order"], ["legacy", "guarded"])
            self.assertTrue((output_dir / "guarded" / "holdout_report.json").is_file())
            self.assertTrue((output_dir / "legacy" / "holdout_report.json").is_file())
            self.assertTrue((output_dir / "comparison_summary.json").is_file())


if __name__ == "__main__":
    unittest.main()
