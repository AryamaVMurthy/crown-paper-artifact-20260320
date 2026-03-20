#!/usr/bin/env python3
"""Build a consolidated Gemma1B knob and cache benchmark inventory."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

REPORT_SPECS = (
    ("cpu_threads", "docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json", "thread_count"),
    ("cpu_cache", "docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json", "cache_state"),
    ("npu_cache", "docs/reports/gemma1b_npu_cache_sweep_20260317/report.json", "cache_state"),
    ("npu_vtcm", "docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json", "vtcm_size_mb"),
    ("npu_hvx", "docs/reports/gemma1b_npu_hvx_sweep_20260317/report.json", "num_hvx_threads"),
    ("npu_htp", "docs/reports/gemma1b_npu_htp_sweep_20260318/report.json", "mode"),
    ("npu_htp_vtcm_combo", "docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json", "vtcm_size_mb"),
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args(argv)


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_inventory(*, repo_root: Path, output_dir: Path) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_rows: list[dict[str, object]] = []
    detail_rows: list[dict[str, object]] = []
    for category, relative_path, knob_name in REPORT_SPECS:
        report_path = repo_root / relative_path
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        summary = payload["summary"]
        rows = payload["rows"]
        summary_rows.append(
            {
                "category": category,
                "report_path": relative_path,
                "status": summary["status"],
                "best_speedup_vs_baseline": summary["best_speedup_vs_baseline"],
                "best_latency_ms": summary["best_latency_ms"],
            }
        )
        for row in rows:
            detail_rows.append(
                {
                    "category": category,
                    "knob_name": knob_name,
                    "knob_value": row[knob_name],
                    "status": row["status"],
                    "latency_ms": row["latency_ms"],
                    "report_path": relative_path,
                }
            )
    payload = {
        "summary": summary_rows,
        "rows": detail_rows,
    }
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _write_csv(output_dir / "summary.csv", summary_rows)
    _write_csv(output_dir / "rows.csv", detail_rows)
    (output_dir / "report.md").write_text(_render_markdown(summary_rows, detail_rows), encoding="utf-8")
    return payload


def _render_markdown(summary_rows: list[dict[str, object]], detail_rows: list[dict[str, object]]) -> str:
    lines = [
        "# Gemma1B Knob Inventory",
        "",
        "## Summary",
        "",
        "| category | status | best_speedup_vs_baseline | best_latency_ms | report_path |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in summary_rows:
        lines.append(
            f"| {row['category']} | {row['status']} | {row['best_speedup_vs_baseline']} | {row['best_latency_ms']} | {row['report_path']} |"
        )
    lines.extend(
        [
            "",
            "## Detailed Rows",
            "",
            "| category | knob_name | knob_value | status | latency_ms | report_path |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in detail_rows:
        lines.append(
            f"| {row['category']} | {row['knob_name']} | {row['knob_value']} | {row['status']} | {row['latency_ms']} | {row['report_path']} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    build_inventory(repo_root=args.repo_root, output_dir=args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
