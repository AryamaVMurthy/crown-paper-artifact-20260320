import json
import pathlib
import sys
import tempfile
import unittest


REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_device_cpu_thread_sweep import build_summary, write_report


class LiveDeviceCpuThreadSweepTest(unittest.TestCase):
    def test_build_summary_identifies_best_thread_count_and_speedup(self):
        rows = [
            {
                "stage_id": "gemma270.cpu",
                "thread_count": 1,
                "status": "pass",
                "latency_ms": 1200.0,
                "response_text": "OK",
                "log_path": "/tmp/t1.log",
            },
            {
                "stage_id": "gemma270.cpu",
                "thread_count": 2,
                "status": "pass",
                "latency_ms": 900.0,
                "response_text": "OK",
                "log_path": "/tmp/t2.log",
            },
            {
                "stage_id": "gemma270.cpu",
                "thread_count": 4,
                "status": "pass",
                "latency_ms": 700.0,
                "response_text": "OK",
                "log_path": "/tmp/t4.log",
            },
        ]

        summary = build_summary(rows, baseline_thread_count=1)

        self.assertEqual(summary["baseline_thread_count"], 1)
        self.assertEqual(summary["best_thread_count"], 4)
        self.assertAlmostEqual(summary["best_speedup_vs_baseline"], 1200.0 / 700.0)
        self.assertEqual(summary["pass_count"], 3)
        self.assertEqual(summary["fail_count"], 0)

    def test_write_report_emits_json_markdown_and_html(self):
        summary = {
            "status": "pass",
            "stage_id": "gemma270.cpu",
            "baseline_thread_count": 1,
            "best_thread_count": 4,
            "best_latency_ms": 700.0,
            "best_speedup_vs_baseline": 1.7142857143,
            "pass_count": 3,
            "fail_count": 0,
        }
        rows = [
            {
                "stage_id": "gemma270.cpu",
                "thread_count": 1,
                "status": "pass",
                "latency_ms": 1200.0,
                "response_text": "OK",
                "log_path": "/tmp/t1.log",
            },
            {
                "stage_id": "gemma270.cpu",
                "thread_count": 4,
                "status": "pass",
                "latency_ms": 700.0,
                "response_text": "OK",
                "log_path": "/tmp/t4.log",
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            write_report(output_dir, summary, rows)

            report_json = output_dir / "report.json"
            report_md = output_dir / "report.md"
            report_html = output_dir / "report.html"

            self.assertTrue(report_json.is_file())
            self.assertTrue(report_md.is_file())
            self.assertTrue(report_html.is_file())

            payload = json.loads(report_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["best_thread_count"], 4)
            self.assertEqual(len(payload["rows"]), 2)
            self.assertIn("Gemma270 CPU Thread Sweep", report_md.read_text(encoding="utf-8"))
            self.assertIn("thread_count", report_html.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
