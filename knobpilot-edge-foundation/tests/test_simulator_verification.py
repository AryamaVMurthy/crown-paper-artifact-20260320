import pathlib
import sys
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.ingest import build_repo_measured_context
from simulator.verification import (
    build_scheduler_robustness_report,
    build_simulator_verification_report,
)
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


class SimulatorVerificationTest(unittest.TestCase):
    def test_verification_report_uses_repo_measured_samples(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        measured = build_repo_measured_context(REPO_ROOT)

        report = build_simulator_verification_report(
            registry=registry,
            catalog=catalog,
            calibration_samples=measured.calibration_samples,
            experiment_results=measured.experiment_results,
        )

        self.assertEqual(report.sample_count, len(measured.calibration_samples))
        self.assertGreater(len(report.stage_results), 0)
        self.assertIsNotNone(report.latency_mape)
        self.assertGreaterEqual(report.latency_mape, 0.0)
        self.assertEqual(report.status, "calibrated_variant_holdout")
        self.assertEqual(report.variant_best_match_rate, 1.0)
        self.assertIsNotNone(report.variant_latency_mape)
        self.assertIsNotNone(report.variant_top3_recall)
        self.assertEqual(len(report.variant_holdout_results), 1)
        self.assertIn("lacks repeated measured end-to-end workload sweeps", report.blocking_reason)

    def test_scheduler_robustness_report_covers_multiple_runtime_states(self):
        registry = build_default_registry()
        catalog = build_default_catalog(registry)
        measured = build_repo_measured_context(REPO_ROOT)

        report = build_scheduler_robustness_report(
            registry=registry,
            catalog=catalog,
            calibration_samples=measured.calibration_samples,
        )

        self.assertGreaterEqual(len(report.scenarios), 4)
        scenario_names = {scenario.scenario_id for scenario in report.scenarios}
        self.assertIn("nominal", scenario_names)
        self.assertIn("thermal_pressure", scenario_names)
        self.assertIn("queue_backlog", scenario_names)
        first = report.scenarios[0]
        self.assertGreater(len(first.decisions), 0)
        self.assertIn("selected_manifest_id", first.decisions[0])


if __name__ == "__main__":
    unittest.main()
