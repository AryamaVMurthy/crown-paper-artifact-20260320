import json
import pathlib
import tempfile
import unittest
from unittest import mock

from scripts.run_hierarchical_cache_scheduler import main


class RunHierarchicalCacheSchedulerTest(unittest.TestCase):
    def test_repeated_service_window_delegates_to_resident_runner(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "out"
            with mock.patch("scripts.run_hierarchical_cache_scheduler.run_resident_window_main", return_value=0) as run_resident:
                exit_code = main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--workflow-kind",
                        "repeated_service_window",
                        "--request-count",
                        "8",
                        "--repeated-stage-id",
                        "gemma1b.cpu",
                        "--num-cpu-threads",
                        "8",
                    ]
                )
                self.assertEqual(exit_code, 0)
                decision = json.loads((output_dir / "decision.json").read_text(encoding="utf-8"))
                self.assertEqual(decision["decision"]["scheduler_kind"], "resident_window")
                self.assertIn("lease_action", decision["decision"]["recommendation"])
                run_resident.assert_called_once()

    def test_mixed_stream_delegates_to_live_scheduler(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir) / "out"
            with mock.patch("scripts.run_hierarchical_cache_scheduler.run_live_scheduler_streams_main", return_value=0) as run_mixed:
                exit_code = main(
                    [
                        "--output-dir",
                        str(output_dir),
                        "--workflow-kind",
                        "mixed_stream",
                        "--mixed-scenario",
                        "default",
                    ]
                )
                self.assertEqual(exit_code, 0)
                decision = json.loads((output_dir / "decision.json").read_text(encoding="utf-8"))
                self.assertEqual(decision["decision"]["scheduler_kind"], "mixed_manifest")
                run_mixed.assert_called_once()


if __name__ == "__main__":
    unittest.main()
