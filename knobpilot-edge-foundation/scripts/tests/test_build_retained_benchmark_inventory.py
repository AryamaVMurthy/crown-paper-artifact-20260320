import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module(script_name: str):
    module_path = pathlib.Path(__file__).resolve().parents[1] / script_name
    spec = importlib.util.spec_from_file_location(script_name.replace(".py", ""), module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildRetainedBenchmarkInventoryTest(unittest.TestCase):
    def test_cli_writes_retained_inventory(self):
        module = load_module("build_retained_benchmark_inventory.py")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = pathlib.Path(tmpdir)
            cache_inventory = tmp / "cache_inventory.json"
            cache_inventory.write_text(
                json.dumps(
                    {
                        "cache_runs": [{"stage_id": "fastvlm.cpu", "status": "pass"}],
                        "preload_modes": [{"mode": "smart_preload", "workload_id": "vlm_one_shot"}],
                    }
                ),
                encoding="utf-8",
            )
            gqa_report = tmp / "gqa.json"
            gqa_report.write_text(
                json.dumps(
                    {
                        "rows": [
                            {"latency_ms": 100.0, "correct": True},
                            {"latency_ms": 200.0, "correct": False},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            warm_report = tmp / "warm.json"
            warm_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "status": "pass",
                            "best_warm_manifest_id": "vlm-one-shot-cpu-small",
                            "manifests": {
                                "vlm-one-shot-cpu-small": {"warm_total_speedup": 1.1},
                            },
                        }
                    }
                ),
                encoding="utf-8",
            )
            reset_report = tmp / "reset.json"
            reset_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "status": "pass",
                            "best_reset_manifest_id": "vlm-one-shot-npu-small",
                            "manifests": {
                                "vlm-one-shot-npu-small": {"mean_total_latency_ms": 5000.0},
                            },
                        }
                    }
                ),
                encoding="utf-8",
            )
            scheduler_report = tmp / "scheduler.json"
            scheduler_report.write_text(
                json.dumps(
                    {
                        "status": "pass",
                        "policies": [
                            {
                                "policy_id": "scheduler_support_cache_aware",
                                "status": "pass",
                                "step_count": 4,
                                "total_latency_ms": 1000.0,
                                "total_regret_ms": 0.0,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            hardware_summary = tmp / "hardware.json"
            hardware_summary.write_text(
                json.dumps(
                    {
                        "scenarios": {
                            "nominal": {
                                "workloads": {
                                    "vlm_one_shot": {"best_speedup_vs_baseline": 2.0},
                                }
                            }
                        }
                    }
                ),
                encoding="utf-8",
            )
            measured_acceptance = tmp / "measured_acceptance.json"
            measured_acceptance.write_text(
                json.dumps(
                    {
                        "overall_status": "pass",
                        "pass_count": 15,
                        "fail_count": 0,
                        "scope": "measured_bundle",
                    }
                ),
                encoding="utf-8",
            )
            simulator_verification = tmp / "simulator_verification.json"
            simulator_verification.write_text(
                json.dumps(
                    {
                        "latency_mape": 4.0,
                        "memory_mape": 0.5,
                        "sample_count": 18,
                        "robustness_scenarios": [{"scenario_id": "nominal"}],
                    }
                ),
                encoding="utf-8",
            )
            workload_comparisons = tmp / "workload_comparisons.json"
            workload_comparisons.write_text(
                json.dumps(
                    [
                        {"workload_id": "voice_assistant", "latency_speedup": 1.67},
                        {"workload_id": "multimodal_rag", "latency_speedup": 1.25},
                    ]
                ),
                encoding="utf-8",
            )
            e2e_status = tmp / "status.md"
            e2e_status.write_text(
                "# Status\n\n- acceptance status: `pass`\n- live device status: `pass`\n",
                encoding="utf-8",
            )
            output_dir = tmp / "out"
            rc = module.main(
                [
                    "--output-dir",
                    str(output_dir),
                    "--cache-preload-inventory",
                    str(cache_inventory),
                    "--gqa-report",
                    str(gqa_report),
                    "--fastvlm-warm-report",
                    str(warm_report),
                    "--voice-warm-report",
                    str(warm_report),
                    "--fastvlm-reset-report",
                    str(reset_report),
                    "--scheduler-report",
                    str(scheduler_report),
                    "--hardware-summary",
                    str(hardware_summary),
                    "--measured-acceptance-report",
                    str(measured_acceptance),
                    "--simulator-verification-report",
                    str(simulator_verification),
                    "--workload-comparisons-report",
                    str(workload_comparisons),
                    "--live-status-md",
                    str(e2e_status),
                    "--holdout-status-md",
                    str(e2e_status),
                ]
            )
            self.assertEqual(rc, 0)
            payload = json.loads((output_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["gqa"]["row_count"], 2)
            self.assertEqual(payload["scheduler"]["policy_count"], 1)
            self.assertEqual(payload["measured_bundle"]["overall_status"], "pass")
            self.assertEqual(payload["simulator"]["sample_count"], 18)
            self.assertEqual(payload["status_snapshots"]["live"]["acceptance status"], "pass")
            self.assertIn("Retained Benchmark Inventory", (output_dir / "report.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
