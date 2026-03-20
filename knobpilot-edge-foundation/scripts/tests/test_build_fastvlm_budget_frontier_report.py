"""Tests for FastVLM same-sample budget frontier synthesis."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from scripts.build_fastvlm_budget_frontier_report import (
    build_fastvlm_budget_frontier_report,
    write_report,
)


def _write_baseline_report(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "rows": [
                    {"sample_id": "a", "correct": True, "latency_ms": 100.0, "expected_output": "yes"},
                    {"sample_id": "b", "correct": False, "latency_ms": 140.0, "expected_output": "no"},
                ]
            }
        ),
        encoding="utf-8",
    )


def _write_comparison_run(root: Path, *, budget: int, accuracy: float, ttft_mean_s: float, rows: list[dict[str, object]]) -> None:
    run_dir = root / "gqa_quick500_20260318_000000"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "summary.json").write_text(
        json.dumps(
            {
                "max_visual_tokens": budget,
                "accuracy": accuracy,
                "sample_count": len(rows),
                "ttft_mean_s": ttft_mean_s,
            }
        ),
        encoding="utf-8",
    )
    with (run_dir / "predictions.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")


class FastVlmBudgetFrontierReportTest(unittest.TestCase):
    def test_build_report_detects_strict_dominance_of_96(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            baseline = root / "baseline" / "report.json"
            _write_baseline_report(baseline)
            run160 = root / "run160"
            _write_comparison_run(
                run160,
                budget=160,
                accuracy=0.0,
                ttft_mean_s=0.2,
                rows=[
                    {"sample_id": "a", "answer": "yes", "prediction": "no"},
                    {"sample_id": "b", "answer": "no", "prediction": "yes"},
                ],
            )
            run256 = root / "run256"
            _write_comparison_run(
                run256,
                budget=256,
                accuracy=0.5,
                ttft_mean_s=0.25,
                rows=[
                    {"sample_id": "a", "answer": "yes", "prediction": "yes"},
                    {"sample_id": "b", "answer": "no", "prediction": "yes"},
                ],
            )

            report = build_fastvlm_budget_frontier_report(
                baseline_report_path=baseline,
                comparison_roots=(run160, run256),
            )

            self.assertEqual(report["summary"]["dominant_budget"], 96)
            self.assertFalse(report["summary"]["adaptive_escalation_supported"])
            rows = {int(row["budget"]): row for row in report["rows"]}
            self.assertEqual(rows[160]["fixed_vs_96"], 0)
            self.assertEqual(rows[160]["regressed_vs_96"], 1)
            self.assertFalse(rows[160]["dominates_96"])
            self.assertEqual(rows[256]["fixed_vs_96"], 0)
            self.assertEqual(rows[256]["regressed_vs_96"], 0)

    def test_write_report_emits_expected_files(self) -> None:
        report = {
            "summary": {
                "baseline_budget": 96,
                "sample_count": 50,
                "budgets_evaluated": [96, 160, 256],
                "dominant_budget": 96,
                "dominated_budget_count": 2,
                "adaptive_escalation_supported": False,
                "rejection_reason": "bounded negative result",
            },
            "rows": [
                {
                    "budget": 96,
                    "source": "docs/reports/foo/report.json",
                    "sample_count": 50,
                    "accuracy": 0.64,
                    "mean_latency_ms": 157.6,
                    "speedup_vs_96": 1.0,
                    "accuracy_delta_vs_96": 0.0,
                    "fixed_vs_96": 0,
                    "regressed_vs_96": 0,
                    "same_correct_vs_96": 32,
                    "same_wrong_vs_96": 18,
                    "dominates_96": True,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            write_report(output_dir=out, report=report)
            self.assertTrue((out / "report.json").exists())
            self.assertTrue((out / "report.md").exists())
            self.assertTrue((out / "rows.csv").exists())


if __name__ == "__main__":
    unittest.main()
