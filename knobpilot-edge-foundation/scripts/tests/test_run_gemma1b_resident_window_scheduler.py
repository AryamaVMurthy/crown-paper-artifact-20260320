import pathlib
import sys
import tempfile
import unittest
from unittest import mock


REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.run_gemma1b_resident_window_scheduler import build_scheduler_summary, main


class Gemma1bResidentWindowSchedulerScriptTest(unittest.TestCase):
    def test_build_scheduler_summary_reports_measured_speedups(self):
        recommendation = mock.Mock(
            request_count=8,
            num_cpu_threads=8,
            recommended_policy="cold_then_warm",
            recommended_speedup_vs_nocache=13.58,
            lease_action="open",
            lease_margin_ms=123.4,
            lease_horizon_requests=8,
            reuse_horizon_requests=8.0,
            recommended_total_latency_ms=16890.0,
            nocache_total_latency_ms=229450.0,
            source_report_path="docs/reports/req8.json",
        )
        modes = [
            {
                "mode": "nocache",
                "status": "pass",
                "measured_total_latency_ms": 229450.0,
                "total_with_preload_latency_ms": 229450.0,
                "mean_request_latency_ms": 28681.25,
            },
            {
                "mode": "cold_then_warm",
                "status": "pass",
                "measured_total_latency_ms": 16890.0,
                "total_with_preload_latency_ms": 16890.0,
                "mean_request_latency_ms": 2111.25,
            },
            {
                "mode": "preloaded_warm",
                "status": "pass",
                "measured_total_latency_ms": 13567.0,
                "total_with_preload_latency_ms": 18738.0,
                "mean_request_latency_ms": 1695.875,
            },
        ]

        summary = build_scheduler_summary(recommendation=recommendation, modes=modes)

        self.assertEqual(summary["recommended_policy"], "cold_then_warm")
        self.assertEqual(summary["lease_action"], "open")
        self.assertAlmostEqual(summary["lease_margin_ms"], 123.4)
        self.assertEqual(summary["lease_horizon_requests"], 8)
        self.assertAlmostEqual(summary["reuse_horizon_requests"], 8.0)
        self.assertAlmostEqual(summary["measured_speedup_vs_nocache"], 229450.0 / 16890.0)
        self.assertAlmostEqual(summary["measured_speedup_vs_alternative"], 18738.0 / 16890.0)

    def test_cli_runs_recommended_policy_and_baselines(self):
        fake_recommendation = mock.Mock(
            request_count=8,
            num_cpu_threads=8,
            recommended_policy="cold_then_warm",
            recommended_speedup_vs_nocache=13.58,
            lease_action="open",
            lease_margin_ms=123.4,
            lease_horizon_requests=8,
            reuse_horizon_requests=8.0,
            recommended_total_latency_ms=16890.0,
            nocache_total_latency_ms=229450.0,
            source_report_path="docs/reports/req8.json",
        )
        fake_modes = {
            "nocache": {
                "mode": "nocache",
                "status": "pass",
                "measured_total_latency_ms": 229450.0,
                "total_with_preload_latency_ms": 229450.0,
                "mean_request_latency_ms": 28681.25,
            },
            "cold_then_warm": {
                "mode": "cold_then_warm",
                "status": "pass",
                "measured_total_latency_ms": 16890.0,
                "total_with_preload_latency_ms": 16890.0,
                "mean_request_latency_ms": 2111.25,
            },
            "preloaded_warm": {
                "mode": "preloaded_warm",
                "status": "pass",
                "measured_total_latency_ms": 13567.0,
                "total_with_preload_latency_ms": 18738.0,
                "mean_request_latency_ms": 1695.875,
            },
        }

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "scripts.run_gemma1b_resident_window_scheduler._load_resident_window_controller_class"
        ) as controller_cls_mock, mock.patch(
            "scripts.run_gemma1b_resident_window_scheduler._run_mode",
            side_effect=lambda **kwargs: fake_modes[kwargs["mode"]],
        ):
            controller_cls_mock.return_value.from_surface_path.return_value.recommend.return_value = fake_recommendation
            report_path = pathlib.Path(tmpdir) / "out" / "report.json"
            rc = main(
                [
                    "--output-dir",
                    str(pathlib.Path(tmpdir) / "out"),
                    "--request-count",
                    "8",
                    "--num-cpu-threads",
                    "8",
                ]
            )
            self.assertTrue(report_path.is_file())

        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
