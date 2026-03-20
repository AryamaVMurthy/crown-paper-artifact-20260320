import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.hardware_profile_sweep import (
    apply_hardware_profile,
    build_default_hardware_profiles,
    summarize_hardware_profile_sweep,
    write_hardware_profile_report_streaming,
    write_hardware_profile_report,
)


class HardwareProfileSweepTest(unittest.TestCase):
    def test_build_default_hardware_profiles_includes_measured_npu_modes(self):
        profiles = build_default_hardware_profiles(
            measured_cpu_thread_speedups={1: 1.0},
            measured_npu_mode_speedups={"burst": 1.0, "balanced": 1.08},
            measured_npu_vtcm_speedups={},
            measured_npu_hvx_speedups={},
        )

        profile = next(
            profile for profile in profiles if profile.profile_id == "measured_npu_htp_balanced"
        )

        self.assertEqual(profile.provenance, "measured_device")
        self.assertAlmostEqual(profile.npu_latency_scale, 1.0 / 1.08, places=6)
        self.assertIn("balanced", profile.description)

    def test_build_default_hardware_profiles_includes_measured_npu_vtcm(self):
        profiles = build_default_hardware_profiles(
            measured_cpu_thread_speedups={1: 1.0},
            measured_npu_mode_speedups={"burst": 1.0},
            measured_npu_vtcm_speedups={0: 1.0, 4: 1.12},
            measured_npu_hvx_speedups={},
        )

        profile = next(
            profile for profile in profiles if profile.profile_id == "measured_npu_vtcm_4mb"
        )

        self.assertEqual(profile.provenance, "measured_device")
        self.assertAlmostEqual(profile.npu_latency_scale, 1.0 / 1.12, places=6)
        self.assertIn("4 MB", profile.description)

    def test_build_default_hardware_profiles_includes_measured_npu_hvx(self):
        profiles = build_default_hardware_profiles(
            measured_cpu_thread_speedups={1: 1.0},
            measured_npu_mode_speedups={"burst": 1.0},
            measured_npu_vtcm_speedups={},
            measured_cpu_cache_speedups={},
            measured_npu_cache_speedups={},
            measured_npu_hvx_speedups={0: 1.0, 2: 1.08},
        )

        profile = next(
            profile for profile in profiles if profile.profile_id == "measured_npu_hvx_2"
        )

        self.assertEqual(profile.provenance, "measured_device")
        self.assertAlmostEqual(profile.npu_latency_scale, 1.0 / 1.08, places=6)
        self.assertIn("HVX", profile.description)

    def test_apply_hardware_profile_preserves_provenance(self):
        profiles = build_default_hardware_profiles(
            measured_cpu_thread_speedups={1: 1.0, 4: 1.5},
            measured_npu_mode_speedups={},
            measured_npu_vtcm_speedups={},
            measured_cpu_cache_speedups={},
            measured_npu_cache_speedups={},
            measured_npu_hvx_speedups={},
        )
        profile = next(profile for profile in profiles if profile.profile_id == "measured_cpu_threads_4")
        row = {
            "scenario_id": "nominal",
            "workload_id": "voice_assistant",
            "manifest_id": "voice.assistant.baseline",
            "policy": "baseline",
            "estimate": {
                "total_latency_ms": 1000.0,
                "peak_memory_mb": 900.0,
                "total_transfer_mb": 12.0,
                "quality_score": 0.9,
                "fully_calibrated": True,
                "evidence_sources": ["measured:baseline"],
            },
            "stage_backends": ["cpu", "cpu"],
            "stages": [
                {"stage_id": "whisper.cpu", "backend": "cpu", "latency_ms": 300.0},
                {"stage_id": "gemma270.cpu", "backend": "cpu", "latency_ms": 700.0},
            ],
        }

        tuned = apply_hardware_profile(row, profile)

        self.assertEqual(tuned["hardware_profile"]["profile_id"], "measured_cpu_threads_4")
        self.assertEqual(tuned["hardware_profile"]["provenance"], "measured_device")
        self.assertLess(tuned["estimate"]["total_latency_ms"], row["estimate"]["total_latency_ms"])

    def test_summarize_and_write_report_emit_expected_artifacts(self):
        rows = [
            {
                "scenario_id": "nominal",
                "workload_id": "vlm_one_shot",
                "manifest_id": "vlm.baseline",
                "policy": "baseline",
                "estimate": {
                    "total_latency_ms": 1000.0,
                    "peak_memory_mb": 1000.0,
                    "total_transfer_mb": 10.0,
                    "quality_score": 0.95,
                    "fully_calibrated": True,
                    "evidence_sources": ["measured:baseline"],
                },
                "hardware_profile": {"profile_id": "baseline", "provenance": "baseline"},
            },
            {
                "scenario_id": "nominal",
                "workload_id": "vlm_one_shot",
                "manifest_id": "vlm.baseline",
                "policy": "baseline",
                "estimate": {
                    "total_latency_ms": 800.0,
                    "peak_memory_mb": 980.0,
                    "total_transfer_mb": 8.0,
                    "quality_score": 0.95,
                    "fully_calibrated": True,
                    "evidence_sources": ["doc:zero_copy"],
                },
                "hardware_profile": {
                    "profile_id": "doc_modeled_zero_copy",
                    "provenance": "doc_modeled",
                },
            },
        ]

        summary = summarize_hardware_profile_sweep(rows)
        self.assertEqual(summary["scenario_count"], 1)
        self.assertEqual(
            summary["scenarios"]["nominal"]["workloads"]["vlm_one_shot"]["best_profile"]["profile_id"],
            "doc_modeled_zero_copy",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            write_hardware_profile_report(output_dir, summary, rows)

            report_json = output_dir / "report.json"
            report_md = output_dir / "report.md"
            report_html = output_dir / "report.html"

            self.assertTrue(report_json.is_file())
            self.assertTrue(report_md.is_file())
            self.assertTrue(report_html.is_file())

            payload = json.loads(report_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["scenario_count"], 1)
            self.assertIn("Hardware Profile Sweep", report_md.read_text(encoding="utf-8"))
            self.assertIn("doc_modeled_zero_copy", report_html.read_text(encoding="utf-8"))

    def test_write_hardware_profile_report_streaming_emits_expected_artifacts(self):
        rows = iter(
            [
                {
                    "scenario_id": "nominal",
                    "workload_id": "vlm_one_shot",
                    "manifest_id": "vlm.baseline",
                    "policy": "baseline",
                    "estimate": {
                        "total_latency_ms": 1000.0,
                        "peak_memory_mb": 1000.0,
                        "total_transfer_mb": 10.0,
                        "quality_score": 0.95,
                        "fully_calibrated": True,
                        "evidence_sources": ["measured:baseline"],
                    },
                    "hardware_profile": {"profile_id": "baseline", "provenance": "baseline"},
                },
                {
                    "scenario_id": "nominal",
                    "workload_id": "vlm_one_shot",
                    "manifest_id": "vlm.baseline",
                    "policy": "baseline",
                    "estimate": {
                        "total_latency_ms": 800.0,
                        "peak_memory_mb": 980.0,
                        "total_transfer_mb": 8.0,
                        "quality_score": 0.95,
                        "fully_calibrated": True,
                        "evidence_sources": ["measured:npu"],
                    },
                    "hardware_profile": {
                        "profile_id": "measured_npu_htp_burst",
                        "provenance": "measured_device",
                    },
                },
            ]
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            summary = write_hardware_profile_report_streaming(output_dir, rows)

            report_json = output_dir / "report.json"
            surface_csv = output_dir / "surface.csv"

            self.assertTrue(report_json.is_file())
            self.assertTrue(surface_csv.is_file())
            self.assertEqual(summary["scenario_count"], 1)
            self.assertEqual(
                summary["scenarios"]["nominal"]["workloads"]["vlm_one_shot"]["best_profile"]["profile_id"],
                "measured_npu_htp_burst",
            )
            self.assertIn("measured_npu_htp_burst", surface_csv.read_text(encoding="utf-8"))

    def test_build_default_hardware_profiles_includes_measured_cpu_cache(self):
        profiles = build_default_hardware_profiles(
            measured_cpu_thread_speedups={1: 1.0},
            measured_npu_mode_speedups={"burst": 1.0},
            measured_npu_vtcm_speedups={},
            measured_cpu_cache_speedups={"warm_cache": 1.15},
            measured_npu_cache_speedups={},
            measured_npu_hvx_speedups={},
        )

        profile = next(
            profile for profile in profiles if profile.profile_id == "measured_cpu_cache_warm"
        )

        self.assertEqual(profile.provenance, "measured_device")
        self.assertAlmostEqual(profile.cpu_latency_scale, 1.0 / 1.15, places=6)
        self.assertIn("warm cache", profile.description.lower())

    def test_build_default_hardware_profiles_includes_measured_npu_cache(self):
        profiles = build_default_hardware_profiles(
            measured_cpu_thread_speedups={1: 1.0},
            measured_npu_mode_speedups={"burst": 1.0},
            measured_npu_vtcm_speedups={},
            measured_cpu_cache_speedups={},
            measured_npu_cache_speedups={"warm_cache": 1.08},
            measured_npu_hvx_speedups={},
        )

        profile = next(
            profile for profile in profiles if profile.profile_id == "measured_npu_cache_warm"
        )

        self.assertEqual(profile.provenance, "measured_device")
        self.assertAlmostEqual(profile.npu_latency_scale, 1.0 / 1.08, places=6)
        self.assertIn("warm cache", profile.description.lower())


if __name__ == "__main__":
    unittest.main()
