#!/usr/bin/env python3
"""Build a resident-window scheduler ablation report from the measured service surface."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def build_report(*, surface: dict[str, object]) -> dict[str, object]:
    rows_in = surface.get("rows")
    if not isinstance(rows_in, list) or not rows_in:
        raise ValueError("surface.rows must be a non-empty list")

    rows: list[dict[str, object]] = []
    for row in rows_in:
        nocache_total = float(row["nocache_total_latency_ms"])
        cold_total = float(row["cold_then_warm_total_latency_ms"])
        preload_total = float(row["preloaded_warm_total_with_preload_latency_ms"])
        if cold_total <= preload_total:
            recommended_policy = "cold_then_warm"
            recommended_total = cold_total
            recommended_speedup = float(row["cold_then_warm_speedup_vs_nocache"])
            note = "lazy warm-window open beats serialized preload on retained measured latency"
        else:
            recommended_policy = "preloaded_warm"
            recommended_total = preload_total
            recommended_speedup = float(row["preloaded_warm_speedup_vs_nocache_including_preload"])
            note = "serialized preload beats lazy open on retained measured latency"
        rows.append(
            {
                "request_count": int(row["request_count"]),
                "num_cpu_threads": "" if row.get("num_cpu_threads") is None else int(row["num_cpu_threads"]),
                "nocache_total_latency_ms": nocache_total,
                "cold_then_warm_total_latency_ms": cold_total,
                "preloaded_warm_total_with_preload_latency_ms": preload_total,
                "recommended_policy": recommended_policy,
                "recommended_total_latency_ms": recommended_total,
                "recommended_speedup_vs_nocache": recommended_speedup,
                "recommendation_note": note,
            }
        )

    dominant_policy = max(
        {row["recommended_policy"] for row in rows},
        key=lambda policy: sum(1 for row in rows if row["recommended_policy"] == policy),
    )
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "dominant_policy": dominant_policy,
            "all_rows_agree": all(row["recommended_policy"] == dominant_policy for row in rows),
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    fieldnames = [
        "request_count",
        "num_cpu_threads",
        "nocache_total_latency_ms",
        "cold_then_warm_total_latency_ms",
        "preloaded_warm_total_with_preload_latency_ms",
        "recommended_policy",
        "recommended_total_latency_ms",
        "recommended_speedup_vs_nocache",
        "recommendation_note",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({key: row[key] for key in fieldnames})
    lines = [
        "# Resident-Window Ablation Report",
        "",
        f"- row count: `{report['row_count']}`",
        f"- dominant policy: `{report['summary']['dominant_policy']}`",
        f"- all rows agree: `{report['summary']['all_rows_agree']}`",
        "",
        "| request_count | num_cpu_threads | nocache_total_latency_ms | cold_then_warm_total_latency_ms | preloaded_warm_total_with_preload_latency_ms | recommended_policy | recommended_speedup_vs_nocache | recommendation_note |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['request_count']} | {row['num_cpu_threads']} | {row['nocache_total_latency_ms']} | "
            f"{row['cold_then_warm_total_latency_ms']} | {row['preloaded_warm_total_with_preload_latency_ms']} | "
            f"{row['recommended_policy']} | {row['recommended_speedup_vs_nocache']} | {row['recommendation_note']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--surface-path",
        type=Path,
        default=REPO_ROOT / "docs" / "reports" / "gemma1b_cpu_service_optimization_surface_20260317" / "surface.json",
    )
    args = parser.parse_args(argv)
    surface = json.loads(args.surface_path.read_text(encoding="utf-8"))
    report = build_report(surface=surface)
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
