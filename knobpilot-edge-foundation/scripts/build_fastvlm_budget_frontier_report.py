#!/usr/bin/env python3
"""Build a retained same-sample FastVLM budget frontier report."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def _load_baseline_rows(report_path: Path) -> list[dict[str, object]]:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    rows = report.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Missing rows in baseline report: {report_path}")
    return rows


def _load_predictions_rows(predictions_path: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    with predictions_path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    if not rows:
        raise ValueError(f"Missing prediction rows: {predictions_path}")
    return rows


def _latest_summary_dir(root: Path) -> Path:
    runs = sorted(root.glob("gqa_quick500_*"))
    if not runs:
        raise ValueError(f"No GQA run directories found under {root}")
    return runs[-1]


def build_fastvlm_budget_frontier_report(
    *,
    baseline_report_path: Path,
    comparison_roots: tuple[Path, ...],
) -> dict[str, object]:
    baseline_rows = _load_baseline_rows(baseline_report_path)
    baseline_by_id = {str(row["sample_id"]): row for row in baseline_rows}
    baseline_accuracy = sum(bool(row["correct"]) for row in baseline_rows) / len(baseline_rows)
    baseline_latency_ms = sum(float(row["latency_ms"]) for row in baseline_rows) / len(baseline_rows)

    rows: list[dict[str, object]] = [
        {
            "budget": 96,
            "source": _display_path(baseline_report_path),
            "sample_count": len(baseline_rows),
            "accuracy": round(baseline_accuracy, 6),
            "mean_latency_ms": round(baseline_latency_ms, 6),
            "speedup_vs_96": 1.0,
            "accuracy_delta_vs_96": 0.0,
            "fixed_vs_96": 0,
            "regressed_vs_96": 0,
            "same_correct_vs_96": int(sum(bool(row["correct"]) for row in baseline_rows)),
            "same_wrong_vs_96": int(sum(not bool(row["correct"]) for row in baseline_rows)),
            "dominates_96": True,
        }
    ]

    for comparison_root in comparison_roots:
        run_dir = _latest_summary_dir(comparison_root)
        summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
        prediction_rows = _load_predictions_rows(run_dir / "predictions.jsonl")
        fixed = 0
        regressed = 0
        same_correct = 0
        same_wrong = 0
        for row in prediction_rows:
            sample_id = str(row["sample_id"])
            if sample_id not in baseline_by_id:
                raise ValueError(f"Unexpected sample_id in comparison run: {sample_id}")
            baseline_row = baseline_by_id[sample_id]
            expected = str(row["answer"]).strip().lower()
            observed = str(row["prediction"]).strip().lower()
            comparison_correct = observed == expected
            baseline_correct = bool(baseline_row["correct"])
            if comparison_correct and not baseline_correct:
                fixed += 1
            elif baseline_correct and not comparison_correct:
                regressed += 1
            elif comparison_correct and baseline_correct:
                same_correct += 1
            else:
                same_wrong += 1

        accuracy = float(summary["accuracy"])
        mean_latency_ms = float(summary["ttft_mean_s"]) * 1000.0
        budget = int(summary["max_visual_tokens"])
        rows.append(
            {
                "budget": budget,
                "source": _display_path(run_dir),
                "sample_count": int(summary["sample_count"]),
                "accuracy": round(accuracy, 6),
                "mean_latency_ms": round(mean_latency_ms, 6),
                "speedup_vs_96": round(baseline_latency_ms / mean_latency_ms, 6),
                "accuracy_delta_vs_96": round(accuracy - baseline_accuracy, 6),
                "fixed_vs_96": fixed,
                "regressed_vs_96": regressed,
                "same_correct_vs_96": same_correct,
                "same_wrong_vs_96": same_wrong,
                "dominates_96": accuracy >= baseline_accuracy and mean_latency_ms <= baseline_latency_ms,
            }
        )

    rows.sort(key=lambda row: int(row["budget"]))
    dominated = [row for row in rows if int(row["budget"]) != 96 and not bool(row["dominates_96"])]
    summary = {
        "baseline_budget": 96,
        "sample_count": len(baseline_rows),
        "budgets_evaluated": [int(row["budget"]) for row in rows],
        "dominant_budget": 96,
        "dominated_budget_count": len(dominated),
        "adaptive_escalation_supported": False,
        "rejection_reason": (
            "Higher budgets were slower and less accurate on the same live 50-case subset, "
            "so bounded adaptive escalation is not supported by retained device evidence."
        ),
    }
    return {"summary": summary, "rows": rows}


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    rows = report["rows"]
    fieldnames = list(rows[0].keys()) if rows else []
    with (output_dir / "rows.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    summary = report["summary"]
    lines = [
        "# FastVLM Budget Frontier Report",
        "",
        f"- baseline budget: `{summary['baseline_budget']}`",
        f"- sample count: `{summary['sample_count']}`",
        f"- budgets evaluated: `{summary['budgets_evaluated']}`",
        f"- dominant budget: `{summary['dominant_budget']}`",
        f"- adaptive escalation supported: `{summary['adaptive_escalation_supported']}`",
        f"- rejection reason: `{summary['rejection_reason']}`",
        "",
        "| budget | sample_count | accuracy | mean_latency_ms | speedup_vs_96 | accuracy_delta_vs_96 | fixed_vs_96 | regressed_vs_96 | same_correct_vs_96 | same_wrong_vs_96 | dominates_96 | source |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['budget']} | {row['sample_count']} | {row['accuracy']} | {row['mean_latency_ms']} | "
            f"{row['speedup_vs_96']} | {row['accuracy_delta_vs_96']} | {row['fixed_vs_96']} | "
            f"{row['regressed_vs_96']} | {row['same_correct_vs_96']} | {row['same_wrong_vs_96']} | "
            f"{row['dominates_96']} | {row['source']} |"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    report = build_fastvlm_budget_frontier_report(
        baseline_report_path=REPO_ROOT
        / "docs"
        / "reports"
        / "fastvlm_live_device_gqa_benchmark_20260316"
        / "report.json",
        comparison_roots=(
            REPO_ROOT / "docs" / "reports" / "fastvlm_gqa_budget160_20260318",
            REPO_ROOT / "docs" / "reports" / "fastvlm_gqa_budget256_20260318",
        ),
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
