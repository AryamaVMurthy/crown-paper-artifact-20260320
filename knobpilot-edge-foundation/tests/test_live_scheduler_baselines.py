import pathlib
import sys
import tempfile
import unittest
from unittest import mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_scheduler_baselines import evaluate_live_scheduler_baselines
from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot, StageExecutionSpec
from executor.device_workloads import DeviceStageResult, DeviceWorkloadResult
from scheduler.planner import SchedulerDecision
from simulator.model import PlanEstimate


class LiveSchedulerBaselinesTest(unittest.TestCase):
    def test_evaluate_live_scheduler_baselines_reports_regret_and_prediction_error(self):
        manifests = {
            "vlm_one_shot": [
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-cpu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),),
                    metadata={"policy": "static_cpu"},
                ),
                BenchmarkRunManifest(
                    manifest_id="vlm-one-shot-npu-small",
                    workload_id="vlm_one_shot",
                    stages=(StageExecutionSpec("fastvlm.npu", "fastvlm.img512.tokens96.frames1"),),
                    metadata={"policy": "latency_first"},
                ),
            ]
        }

        scheduler_decision = SchedulerDecision(
            selected_manifest_id="vlm-one-shot-npu-small",
            score=85.0,
            estimate=PlanEstimate(
                total_latency_ms=260.0,
                peak_memory_mb=950.0,
                total_transfer_mb=24.0,
                quality_score=0.91,
                stage_estimates=(),
                fully_calibrated=True,
                uncalibrated_stage_ids=(),
                evidence_sources=("unit-estimate",),
            ),
            ranking=(("vlm-one-shot-npu-small", 85.0), ("vlm-one-shot-cpu-small", 70.0)),
        )

        measured_results = {
            "vlm-one-shot-cpu-small": DeviceWorkloadResult(
                workload_id="vlm_one_shot",
                manifest_id="vlm-one-shot-cpu-small",
                status="pass",
                total_latency_ms=620.0,
                output_text="caption",
                stages=(
                    DeviceStageResult(
                        stage_id="fastvlm.cpu",
                        status="pass",
                        backend="cpu",
                        latency_ms=620.0,
                        response_text="caption",
                        log_path="/tmp/cpu.log",
                        metadata={},
                    ),
                ),
                metadata={"semantic_pass": True, "semantic_checks": []},
            ),
            "vlm-one-shot-npu-small": DeviceWorkloadResult(
                workload_id="vlm_one_shot",
                manifest_id="vlm-one-shot-npu-small",
                status="pass",
                total_latency_ms=300.0,
                output_text="caption",
                stages=(
                    DeviceStageResult(
                        stage_id="fastvlm.npu",
                        status="pass",
                        backend="npu",
                        latency_ms=300.0,
                        response_text="caption",
                        log_path="/tmp/npu.log",
                        metadata={},
                    ),
                ),
                metadata={"semantic_pass": True, "semantic_checks": []},
            ),
        }

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "eval.live_scheduler_baselines.run_manifest_pipeline",
            side_effect=lambda manifest, **_: measured_results[manifest.manifest_id],
        ), mock.patch(
            "eval.live_scheduler_baselines.build_default_registry",
            return_value={},
        ), mock.patch(
            "eval.live_scheduler_baselines.build_default_catalog",
            return_value=object(),
        ), mock.patch(
            "eval.live_scheduler_baselines._build_scheduler",
            return_value=mock.Mock(
                choose=mock.Mock(return_value=scheduler_decision),
                registry={},
                catalog=object(),
                simulator=object(),
            ),
        ):
            report = evaluate_live_scheduler_baselines(
                candidate_manifests=manifests,
                output_dir=pathlib.Path(tmpdir),
                runtime_state=RuntimeStateSnapshot(queue_depth=1, thermal_headroom=0.8),
            )

        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["workload_count"], 1)
        workload = report["workloads"][0]
        self.assertEqual(workload["scheduler_selected_manifest_id"], "vlm-one-shot-npu-small")
        self.assertEqual(workload["measured_best_manifest_id"], "vlm-one-shot-npu-small")
        self.assertAlmostEqual(workload["scheduler_regret_ms"], 0.0)
        self.assertAlmostEqual(workload["scheduler_prediction_error_ms"], 40.0)
        self.assertEqual(workload["static_baselines"]["static_cpu"]["manifest_id"], "vlm-one-shot-cpu-small")
        self.assertAlmostEqual(
            workload["static_baselines"]["static_cpu"]["speedup_vs_scheduler"],
            620.0 / 300.0,
        )
        self.assertEqual(len(workload["candidates"]), 2)


if __name__ == "__main__":
    unittest.main()
