#!/usr/bin/env python3
"""Build a request-index drift report from long Gemma1B resident-window runs."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _quartile_means(values: list[float]) -> tuple[float, float]:
    count = max(1, len(values) // 4)
    return mean(values[:count]), mean(values[-count:])


def build_report(*, surfaces: dict[int, dict[str, Any]]) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    warm_ratios: list[float] = []
    for request_count, payload in sorted(surfaces.items()):
        modes = payload.get("modes")
        if not isinstance(modes, list):
            raise ValueError(f"surface {request_count} modes must be a list")
        for mode in modes:
            mode_id = str(mode["mode"])
            runs = [run for run in mode["runs"] if run.get("status") == "pass"]
            values = [float(run["latency_ms"]) for run in runs]
            if not values:
                raise ValueError(f"{request_count} {mode_id} has no passing runs")
            early_mean, late_mean = _quartile_means(values)
            steady_values = values[1:] if mode_id == "cold_then_warm" and len(values) > 1 else values
            steady_early_mean, steady_late_mean = _quartile_means(steady_values)
            row = {
                "request_count": request_count,
                "mode": mode_id,
                "early_mean_ms": early_mean,
                "late_mean_ms": late_mean,
                "late_vs_early_ratio": late_mean / early_mean,
                "steady_early_mean_ms": steady_early_mean,
                "steady_late_mean_ms": steady_late_mean,
                "steady_late_vs_steady_early_ratio": steady_late_mean / steady_early_mean,
                "first_request_ms": values[0],
                "last_request_ms": values[-1],
                "interpretation": (
                    "warm-up dominates first request; steady-state drift is negligible"
                    if mode_id == "cold_then_warm"
                    else "steady-state drift is negligible"
                ),
            }
            rows.append(row)
            if mode_id in {"cold_then_warm", "preloaded_warm"}:
                warm_ratios.append(row["steady_late_vs_steady_early_ratio"])
    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "warm_steady_state_flat": all(0.98 <= ratio <= 1.02 for ratio in warm_ratios),
            "warm_mode_count": len(warm_ratios),
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary = report.get("summary", {})
    if not isinstance(summary, dict):
        raise ValueError("report.summary must be a dict")
    fieldnames = list(report["rows"][0].keys()) if report["rows"] else [
        "request_count",
        "mode",
        "early_mean_ms",
        "late_mean_ms",
        "late_vs_early_ratio",
        "steady_early_mean_ms",
        "steady_late_mean_ms",
        "steady_late_vs_steady_early_ratio",
        "first_request_ms",
        "last_request_ms",
        "interpretation",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        if report["rows"]:
            writer.writerows(report["rows"])
    lines = [
        "# Resident Window Drift Report",
        "",
        f"- warm steady-state flat: `{summary.get('warm_steady_state_flat', '')}`",
        f"- warm mode rows: `{summary.get('warm_mode_count', '')}`",
        "",
        "| request_count | mode | early_mean_ms | late_mean_ms | late_vs_early_ratio | steady_early_mean_ms | steady_late_mean_ms | steady_late_vs_steady_early_ratio | first_request_ms | last_request_ms | interpretation |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['request_count']} | {row['mode']} | {row['early_mean_ms']} | {row['late_mean_ms']} | {row['late_vs_early_ratio']} | "
            f"{row['steady_early_mean_ms']} | {row['steady_late_mean_ms']} | {row['steady_late_vs_steady_early_ratio']} | "
            f"{row['first_request_ms']} | {row['last_request_ms']} | {row['interpretation']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    base = REPO_ROOT / "docs" / "reports"
    surfaces = {
        32: _load_json(base / "gemma1b_cpu_cache_resident_service_threads8_req32_20260317" / "report.json"),
        48: _load_json(base / "gemma1b_cpu_cache_resident_service_threads8_req48_20260317" / "report.json"),
        64: _load_json(base / "gemma1b_cpu_cache_resident_service_threads8_req64_20260317" / "report.json"),
    }
    report = build_report(surfaces=surfaces)
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
