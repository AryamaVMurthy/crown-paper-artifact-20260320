import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest


def load_module():
    module_path = (
        pathlib.Path(__file__).resolve().parents[1]
        / "run_live_device_fastvlm_gqa_study.py"
    )
    spec = importlib.util.spec_from_file_location(
        "run_live_device_fastvlm_gqa_study",
        module_path,
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class LiveDeviceFastVlmGqaStudyTest(unittest.TestCase):
    def test_select_samples_uses_sample_n_prefix(self):
        module = load_module()
        samples = [
            {"sample_id": "a"},
            {"sample_id": "b"},
            {"sample_id": "c"},
        ]

        selected = module.select_samples(samples, sample_n=2, sample_ids=None)

        self.assertEqual(selected, [{"sample_id": "a"}, {"sample_id": "b"}])

    def test_select_samples_uses_explicit_ids_in_order(self):
        module = load_module()
        samples = [
            {"sample_id": "a"},
            {"sample_id": "b"},
            {"sample_id": "c"},
        ]

        selected = module.select_samples(samples, sample_n=None, sample_ids=["c", "a"])

        self.assertEqual(selected, [{"sample_id": "c"}, {"sample_id": "a"}])

    def test_build_summary_computes_accuracy_and_latency(self):
        module = load_module()
        rows = [
            {"case_id": "gqa_study.a", "correct": True, "latency_ms": 200.0},
            {"case_id": "gqa_study.b", "correct": False, "latency_ms": 300.0},
            {"case_id": "gqa_study.c", "correct": True, "latency_ms": 250.0},
        ]

        summary = module.build_summary(rows, minimum_accuracy=0.50)

        self.assertEqual(summary["case_count"], 3)
        self.assertEqual(summary["correct_count"], 2)
        self.assertEqual(summary["incorrect_count"], 1)
        self.assertAlmostEqual(summary["accuracy"], 2 / 3)
        self.assertAlmostEqual(summary["latency_mean_ms"], 250.0)
        self.assertEqual(summary["status"], "pass")

    def test_write_report_emits_json_markdown_and_html(self):
        module = load_module()
        summary = {
            "status": "pass",
            "case_count": 2,
            "correct_count": 2,
            "incorrect_count": 0,
            "accuracy": 1.0,
            "minimum_accuracy": 0.55,
            "latency_mean_ms": 240.0,
            "matcher": "lfm2vl_bench.eval_gqa.is_correct_gqa_answer",
        }
        rows = [
            {
                "case_id": "gqa_study.10579961",
                "sample_id": "10579961",
                "expected_output": "yes",
                "observed_output": "yes",
                "correct": True,
                "latency_ms": 240.0,
            },
            {
                "case_id": "gqa_study.07429187",
                "sample_id": "07429187",
                "expected_output": "no",
                "observed_output": "no",
                "correct": True,
                "latency_ms": 241.0,
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = pathlib.Path(tmpdir)
            module.write_report(output_dir, summary, rows)

            report_json = output_dir / "report.json"
            report_md = output_dir / "report.md"
            report_html = output_dir / "report.html"

            self.assertTrue(report_json.is_file())
            self.assertTrue(report_md.is_file())
            self.assertTrue(report_html.is_file())

            payload = json.loads(report_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["case_count"], 2)
            self.assertEqual(len(payload["rows"]), 2)
            self.assertIn("FastVLM Live Device GQA Benchmark", report_md.read_text(encoding="utf-8"))
            self.assertIn("gqa_study.10579961", report_html.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
