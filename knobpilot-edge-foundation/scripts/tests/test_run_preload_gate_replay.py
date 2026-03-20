import pathlib
import sys
import tempfile
import unittest
from dataclasses import dataclass


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.replay_scheduler_streams import replay_preload_gate_from_report_policy
from eval.live_scheduler_streams import StreamPolicy
from executor.manifests import BenchmarkRunManifest, StageExecutionSpec


@dataclass(frozen=True)
class _FakeEstimate:
    total_latency_ms: float
    peak_memory_mb: float = 0.0
    total_transfer_mb: float = 0.0
    quality_score: float = 1.0
    stage_estimates: tuple = ()
    fully_calibrated: bool = True
    uncalibrated_stage_ids: tuple[str, ...] = ()
    evidence_sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class _FakeDecision:
    selected_manifest_id: str
    planned_preloads: tuple[str, ...]
    planned_evictions: tuple[str, ...] = ()
    predicted_warm_stage_ids_after: tuple[str, ...] = ()
    selected_bundle_kind: str = "serial"
    fallback_reason: str | None = None
    estimate: _FakeEstimate | None = None
    score: float = 0.0
    ranking: tuple[tuple[str, float], ...] = ()


class _FakeScheduler:
    def __init__(self, *, selected_manifest_id: str, planned_preloads: tuple[str, ...]):
        self.selected_manifest_id = selected_manifest_id
        self.planned_preloads = planned_preloads
        self.runtime_states = []

    def choose(self, manifests, runtime_state, policy_metadata=None):
        self.runtime_states.append(runtime_state)
        selected_manifest_id = manifests[0].manifest_id if manifests else self.selected_manifest_id
        return _FakeDecision(
            selected_manifest_id=selected_manifest_id,
            planned_preloads=self.planned_preloads,
        )


class PreloadGateReplayTest(unittest.TestCase):
    def test_replay_suppresses_preload_and_reports_counterfactual_speedup(self):
        report = {
            "policy_id": "scheduler_support_warmset_budgeted",
            "status": "pass",
            "policies": [
                {
                    "policy_id": "scheduler_support_warmset_budgeted",
                    "selection_mode": "scheduler",
                    "cache_aware": True,
                    "status": "pass",
                    "steps": [
                        {
                            "step_id": "step-001-voice-cold",
                            "workload_id": "voice_assistant",
                            "queue_depth": 1,
                            "thermal_headroom": 0.8,
                            "selected_manifest_id": "voice-assistant-hybrid-small",
                            "measured_latency_ms": 3886.727,
                            "preload_total_latency_ms": 8653.873,
                            "executed_preloads": ["voice-assistant-npu-small"],
                            "planned_preloads": ["whisper.npu"],
                            "selected_estimate": {"total_latency_ms": 696.864},
                            "effective_hot_stage_ids_before": [],
                            "effective_warm_stage_states_before": [],
                            "upcoming_stage_ids": ["whisper.cpu", "gemma270.npu", "whisper.npu"],
                            "selected_manifest_metadata": {},
                        }
                    ],
                    "total_latency_ms": 12540.6,
                }
            ],
        }
        policy = StreamPolicy(
            policy_id="scheduler_support_warmset_budgeted",
            selection_mode="scheduler",
            candidate_manifests={
                "voice_assistant": [
                    BenchmarkRunManifest(
                        manifest_id="voice-assistant-hybrid-small",
                        workload_id="voice_assistant",
                        stages=(
                            StageExecutionSpec("whisper.cpu", "whisper.chunk1.overlap_small"),
                            StageExecutionSpec("gemma270.npu", "gemma.greedy.ctx1024.out32"),
                        ),
                    )
                ]
            },
            cache_aware=True,
            metadata={"preload_min_queue_depth": 2},
        )
        scheduler = _FakeScheduler(
            selected_manifest_id="voice-assistant-hybrid-small",
            planned_preloads=(),
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            result = replay_preload_gate_from_report_policy(
                report=report,
                policy=policy,
                scheduler=scheduler,
                output_dir=output_dir,
            )

        self.assertEqual(result["status"], "pass")
        self.assertAlmostEqual(result["baseline_total_latency_ms"], 12540.6)
        self.assertAlmostEqual(result["counterfactual_total_latency_ms"], 3886.727)
        self.assertGreater(result["speedup_vs_baseline"], 3.0)
        self.assertEqual(result["steps"][0]["replayed_preloads"], [])
        self.assertNotIn("lease_action", result["steps"][0])

    def test_replay_populates_future_queue_workload_ids_from_source_steps(self):
        report = {
            "policy_id": "scheduler_support_warmset_budgeted",
            "status": "pass",
            "policies": [
                {
                    "policy_id": "scheduler_support_warmset_budgeted",
                    "selection_mode": "scheduler",
                    "cache_aware": True,
                    "status": "pass",
                    "steps": [
                        {
                            "step_id": "step-001-rag-cold",
                            "workload_id": "multimodal_rag",
                            "queue_depth": 1,
                            "thermal_headroom": 0.8,
                            "selected_manifest_id": "rag-mixed",
                            "measured_latency_ms": 2000.0,
                            "preload_total_latency_ms": 250.0,
                            "executed_preloads": ["fastvlm.cpu"],
                            "planned_preloads": ["fastvlm.cpu"],
                            "selected_estimate": {"total_latency_ms": 1750.0},
                            "effective_hot_stage_ids_before": [],
                            "effective_warm_stage_states_before": [],
                            "upcoming_stage_ids": ["fastvlm.cpu", "embeddinggemma.cpu"],
                            "selected_manifest_metadata": {},
                        },
                        {
                            "step_id": "step-002-vlm-repeat",
                            "workload_id": "vlm_one_shot",
                            "queue_depth": 1,
                            "thermal_headroom": 0.8,
                            "selected_manifest_id": "vlm-cpu-small",
                            "measured_latency_ms": 1500.0,
                            "preload_total_latency_ms": 0.0,
                            "executed_preloads": [],
                            "planned_preloads": [],
                            "selected_estimate": {"total_latency_ms": 1500.0},
                            "effective_hot_stage_ids_before": ["fastvlm.cpu"],
                            "effective_warm_stage_states_before": [],
                            "upcoming_stage_ids": [],
                            "selected_manifest_metadata": {},
                        },
                    ],
                    "total_latency_ms": 3750.0,
                }
            ],
        }
        policy = StreamPolicy(
            policy_id="scheduler_support_warmset_budgeted",
            selection_mode="scheduler",
            candidate_manifests={
                "multimodal_rag": [
                    BenchmarkRunManifest(
                        manifest_id="rag-mixed",
                        workload_id="multimodal_rag",
                        stages=(
                            StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),
                            StageExecutionSpec("embeddinggemma.cpu", "embed.small"),
                        ),
                    )
                ],
                "vlm_one_shot": [
                    BenchmarkRunManifest(
                        manifest_id="vlm-cpu-small",
                        workload_id="vlm_one_shot",
                        stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                    )
                ],
            },
            cache_aware=True,
            metadata={"preload_min_queue_depth": 2},
        )
        scheduler = _FakeScheduler(
            selected_manifest_id="rag-mixed",
            planned_preloads=(),
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            replay_preload_gate_from_report_policy(
                report=report,
                policy=policy,
                scheduler=scheduler,
                output_dir=output_dir,
            )

        self.assertEqual(scheduler.runtime_states[0].queue_workload_ids, ("vlm_one_shot",))
        self.assertEqual(scheduler.runtime_states[1].queue_workload_ids, ())

    def test_replay_can_disable_future_queue_workload_ids_for_baseline_comparison(self):
        report = {
            "policy_id": "scheduler_support_warmset_budgeted",
            "status": "pass",
            "policies": [
                {
                    "policy_id": "scheduler_support_warmset_budgeted",
                    "selection_mode": "scheduler",
                    "cache_aware": True,
                    "status": "pass",
                    "steps": [
                        {
                            "step_id": "step-001-rag-cold",
                            "workload_id": "multimodal_rag",
                            "queue_depth": 1,
                            "thermal_headroom": 0.8,
                            "selected_manifest_id": "rag-mixed",
                            "measured_latency_ms": 2000.0,
                            "preload_total_latency_ms": 250.0,
                            "executed_preloads": ["fastvlm.cpu"],
                            "planned_preloads": ["fastvlm.cpu"],
                            "selected_estimate": {"total_latency_ms": 1750.0},
                            "effective_hot_stage_ids_before": [],
                            "effective_warm_stage_states_before": [],
                            "upcoming_stage_ids": ["fastvlm.cpu", "embeddinggemma.cpu"],
                            "selected_manifest_metadata": {},
                        },
                        {
                            "step_id": "step-002-vlm-repeat",
                            "workload_id": "vlm_one_shot",
                            "queue_depth": 1,
                            "thermal_headroom": 0.8,
                            "selected_manifest_id": "vlm-cpu-small",
                            "measured_latency_ms": 1500.0,
                            "preload_total_latency_ms": 0.0,
                            "executed_preloads": [],
                            "planned_preloads": [],
                            "selected_estimate": {"total_latency_ms": 1500.0},
                            "effective_hot_stage_ids_before": ["fastvlm.cpu"],
                            "effective_warm_stage_states_before": [],
                            "upcoming_stage_ids": [],
                            "selected_manifest_metadata": {},
                        },
                    ],
                    "total_latency_ms": 3750.0,
                }
            ],
        }
        policy = StreamPolicy(
            policy_id="scheduler_support_warmset_budgeted",
            selection_mode="scheduler",
            candidate_manifests={
                "multimodal_rag": [
                    BenchmarkRunManifest(
                        manifest_id="rag-mixed",
                        workload_id="multimodal_rag",
                        stages=(
                            StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),
                            StageExecutionSpec("embeddinggemma.cpu", "embed.small"),
                        ),
                    )
                ],
                "vlm_one_shot": [
                    BenchmarkRunManifest(
                        manifest_id="vlm-cpu-small",
                        workload_id="vlm_one_shot",
                        stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                    )
                ],
            },
            cache_aware=True,
            metadata={"preload_min_queue_depth": 2},
        )
        scheduler = _FakeScheduler(
            selected_manifest_id="rag-mixed",
            planned_preloads=(),
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            replay_preload_gate_from_report_policy(
                report=report,
                policy=policy,
                scheduler=scheduler,
                output_dir=output_dir,
                include_queue_workload_ids=False,
            )

        self.assertEqual(scheduler.runtime_states[0].queue_workload_ids, ())
        self.assertEqual(scheduler.runtime_states[1].queue_workload_ids, ())


if __name__ == "__main__":
    unittest.main()
