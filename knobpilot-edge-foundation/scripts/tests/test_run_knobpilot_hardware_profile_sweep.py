import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock


def load_module():
    module_path = (
        pathlib.Path(__file__).resolve().parents[1]
        / "run_knobpilot_hardware_profile_sweep.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_knobpilot_hardware_profile_sweep",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class RunKnobPilotHardwareProfileSweepScriptTest(unittest.TestCase):
    def test_cli_emits_expected_artifacts(self):
        module = load_module()
        fake_summary = {"scenario_count": 1, "scenarios": {"nominal": {"workloads": {}}}}

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "hardware_profile_sweep"
            with mock.patch.object(module, "run_knob_sweep", return_value=[]), mock.patch.object(
                module, "build_default_hardware_profiles", return_value=[]
            ), mock.patch.object(
                module, "write_hardware_profile_report_streaming",
                return_value=fake_summary,
            ) as write_mock:
                rc = module.main(["--output-dir", str(output_dir)])

            self.assertEqual(rc, 0)
            write_mock.assert_called_once()

    def test_cli_loads_measured_npu_htp_speedups(self):
        module = load_module()
        fake_summary = {"scenario_count": 0, "scenarios": {}}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            output_dir = tmpdir_path / "hardware_profile_sweep"
            htp_report = tmpdir_path / "gemma270_npu_htp_report.json"
            htp_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "baseline_mode": "burst",
                            "baseline_latency_ms": 60.0,
                        },
                        "rows": [
                            {"mode": "burst", "latency_ms": 60.0},
                            {"mode": "balanced", "latency_ms": 50.0},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with mock.patch.object(module, "run_knob_sweep", return_value=[]), mock.patch.object(
                module, "write_hardware_profile_report_streaming",
                return_value=fake_summary,
            ), mock.patch.object(module, "build_default_hardware_profiles") as profiles_mock:
                profiles_mock.return_value = []
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--npu-htp-sweep-report",
                        str(htp_report),
                    ]
                )

            self.assertEqual(rc, 0)
            profiles_mock.assert_called_once_with(
                measured_cpu_thread_speedups={1: 1.0},
                measured_npu_mode_speedups={"burst": 1.0, "balanced": 1.2},
                measured_npu_vtcm_speedups={},
                measured_cpu_cache_speedups={},
                measured_npu_cache_speedups={},
                measured_npu_hvx_speedups={},
            )

    def test_cli_loads_measured_npu_vtcm_speedups(self):
        module = load_module()
        fake_summary = {"scenario_count": 0, "scenarios": {}}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            output_dir = tmpdir_path / "hardware_profile_sweep"
            vtcm_report = tmpdir_path / "gemma270_npu_vtcm_report.json"
            vtcm_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "baseline_vtcm_size_mb": 0,
                            "baseline_latency_ms": 60.0,
                        },
                        "rows": [
                            {"vtcm_size_mb": 0, "latency_ms": 60.0},
                            {"vtcm_size_mb": 4, "latency_ms": 50.0},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with mock.patch.object(module, "run_knob_sweep", return_value=[]), mock.patch.object(
                module, "write_hardware_profile_report_streaming",
                return_value=fake_summary,
            ), mock.patch.object(module, "build_default_hardware_profiles") as profiles_mock:
                profiles_mock.return_value = []
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--npu-vtcm-sweep-report",
                        str(vtcm_report),
                    ]
                )

            self.assertEqual(rc, 0)
            profiles_mock.assert_called_once_with(
                measured_cpu_thread_speedups={1: 1.0},
                measured_npu_mode_speedups={},
                measured_npu_vtcm_speedups={0: 1.0, 4: 1.2},
                measured_cpu_cache_speedups={},
                measured_npu_cache_speedups={},
                measured_npu_hvx_speedups={},
            )

    def test_cli_loads_measured_npu_hvx_speedups(self):
        module = load_module()
        fake_summary = {"scenario_count": 0, "scenarios": {}}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            output_dir = tmpdir_path / "hardware_profile_sweep"
            hvx_report = tmpdir_path / "gemma270_npu_hvx_report.json"
            hvx_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "baseline_num_hvx_threads": 0,
                            "baseline_latency_ms": 60.0,
                        },
                        "rows": [
                            {"num_hvx_threads": 0, "latency_ms": 60.0},
                            {"num_hvx_threads": 2, "latency_ms": 50.0},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with mock.patch.object(module, "run_knob_sweep", return_value=[]), mock.patch.object(
                module, "write_hardware_profile_report_streaming",
                return_value=fake_summary,
            ), mock.patch.object(module, "build_default_hardware_profiles") as profiles_mock:
                profiles_mock.return_value = []
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--npu-hvx-sweep-report",
                        str(hvx_report),
                    ]
                )

            self.assertEqual(rc, 0)
            profiles_mock.assert_called_once_with(
                measured_cpu_thread_speedups={1: 1.0},
                measured_npu_mode_speedups={},
                measured_npu_vtcm_speedups={},
                measured_cpu_cache_speedups={},
                measured_npu_cache_speedups={},
                measured_npu_hvx_speedups={0: 1.0, 2: 1.2},
            )

    def test_cli_loads_measured_cpu_and_npu_cache_speedups(self):
        module = load_module()
        fake_summary = {"scenario_count": 0, "scenarios": {}}

        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = pathlib.Path(tmpdir)
            output_dir = tmpdir_path / "hardware_profile_sweep"
            cpu_report = tmpdir_path / "gemma270_cpu_cache_report.json"
            npu_report = tmpdir_path / "gemma270_npu_cache_report.json"
            cpu_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "baseline_cache_state": "nocache",
                            "baseline_latency_ms": 900.0,
                        },
                        "rows": [
                            {"cache_state": "nocache", "latency_ms": 900.0},
                            {"cache_state": "warm_cache", "latency_ms": 750.0},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            npu_report.write_text(
                json.dumps(
                    {
                        "summary": {
                            "baseline_cache_state": "nocache",
                            "baseline_latency_ms": 60.0,
                        },
                        "rows": [
                            {"cache_state": "nocache", "latency_ms": 60.0},
                            {"cache_state": "warm_cache", "latency_ms": 50.0},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with mock.patch.object(module, "run_knob_sweep", return_value=[]), mock.patch.object(
                module, "write_hardware_profile_report_streaming",
                return_value=fake_summary,
            ), mock.patch.object(module, "build_default_hardware_profiles") as profiles_mock:
                profiles_mock.return_value = []
                rc = module.main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--cpu-cache-sweep-report",
                        str(cpu_report),
                        "--npu-cache-sweep-report",
                        str(npu_report),
                    ]
                )

            self.assertEqual(rc, 0)
            profiles_mock.assert_called_once_with(
                measured_cpu_thread_speedups={1: 1.0},
                measured_npu_mode_speedups={},
                measured_npu_vtcm_speedups={},
                measured_cpu_cache_speedups={"nocache": 1.0, "warm_cache": 1.2},
                measured_npu_cache_speedups={"nocache": 1.0, "warm_cache": 1.2},
                measured_npu_hvx_speedups={},
            )


if __name__ == "__main__":
    unittest.main()
