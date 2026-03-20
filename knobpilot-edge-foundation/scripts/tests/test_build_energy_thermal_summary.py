import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


def load_module():
    module_path = REPO_ROOT / "scripts" / "build_energy_thermal_summary.py"
    spec = importlib.util.spec_from_file_location("build_energy_thermal_summary", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class BuildEnergyThermalSummaryTest(unittest.TestCase):
    def test_build_summary_collects_workload_stage_and_stream_rows(self):
        module = load_module()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            live_device = tmpdir_path / "live_device.json"
            stream = tmpdir_path / "stream.json"

            live_device.write_text(
                json.dumps(
                    {
                        "workloads": [
                            {
                                "workload_id": "vlm_one_shot",
                                "manifest_id": "vlm-one-shot-cpu-small",
                                "total_latency_ms": 5549.83,
                                "metadata": {
                                    "energy_available": True,
                                    "energy_mj": 203.431,
                                    "mean_power_mw": 36.655,
                                },
                                "stages": [
                                    {
                                        "stage_id": "fastvlm.cpu",
                                        "backend": "cpu",
                                        "latency_ms": 5549.83,
                                        "status": "pass",
                                        "metadata": {
                                            "energy_available": True,
                                            "energy_mj": 203.431,
                                            "mean_power_mw": 36.655,
                                        },
                                    }
                                ],
                            }
                        ],
                        "stage_probes": [
                            {
                                "stage_id": "gemma270.npu",
                                "backend": "npu",
                                "latency_ms": 49.679,
                                "status": "pass",
                                "metadata": {
                                    "energy_available": True,
                                    "energy_mj": 9.969,
                                    "mean_power_mw": 9.194,
                                },
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            stream.write_text(
                json.dumps(
                    {
                        "policies": [
                            {
                                "policy_id": "scheduler_support_cache_aware",
                                "status": "pass",
                                "steps": [
                                    {
                                        "step_id": "step-004-vlm-repeat",
                                        "workload_id": "vlm_one_shot",
                                        "selected_manifest_id": "vlm-one-shot-cpu-small",
                                        "measured_latency_ms": 5326.991185,
                                        "energy_available": True,
                                        "energy_mj": 29.213,
                                        "mean_power_mw": 5.484,
                                        "thermal_headroom": 0.8,
                                        "status": "pass",
                                    }
                                ],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            summary = module.build_summary(
                live_device_report_path=live_device,
                stream_report_path=stream,
            )

        self.assertEqual(summary["status"], "pass")
        self.assertFalse(summary["thermal_available"])
        self.assertEqual(summary["workload_row_count"], 1)
        self.assertEqual(summary["stream_row_count"], 1)
        self.assertEqual(summary["stage_probe_row_count"], 1)
        self.assertEqual(summary["total_row_count"], 3)
        scopes = {row["scope"] for row in summary["rows"]}
        self.assertEqual(scopes, {"workload", "stream_step", "stage_probe"})
        first_workload = next(row for row in summary["rows"] if row["scope"] == "workload")
        self.assertEqual(first_workload["energy_mj"], 203.431)
        self.assertEqual(first_workload["coverage"], "full_workload")
        first_stream = next(row for row in summary["rows"] if row["scope"] == "stream_step")
        self.assertEqual(first_stream["policy_id"], "scheduler_support_cache_aware")
        self.assertEqual(first_stream["energy_mj"], 29.213)


if __name__ == "__main__":
    unittest.main()
