#!/usr/bin/env python3
"""Aggregate cache-state and preload benchmark reports into one inventory bundle."""

from __future__ import annotations

import argparse
from csv import DictWriter
import json
from pathlib import Path


def _parse_mapping_arg(raw_items: list[str]) -> dict[str, Path]:
    mapping: dict[str, Path] = {}
    for raw in raw_items:
        key, sep, value = raw.partition("=")
        if not sep or not key or not value:
            raise ValueError(f"Expected KEY=PATH argument, got: {raw!r}")
        mapping[key] = Path(value)
    return mapping


def _load_cache_runs(mapping: dict[str, Path]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for stage_id, path in sorted(mapping.items()):
        payload = json.loads(path.read_text(encoding="utf-8"))
        summary = payload["summary"]
        rows.append(
            {
                "stage_id": stage_id,
                "report_path": str(path),
                "status": str(summary["status"]),
                "baseline_cache_state": str(summary["baseline_cache_state"]),
                "baseline_latency_ms": float(summary["baseline_latency_ms"]),
                "best_cache_state": str(summary["best_cache_state"]),
                "best_latency_ms": float(summary["best_latency_ms"]),
                "best_speedup_vs_baseline": float(summary["best_speedup_vs_baseline"]),
                "warm_vs_cold_speedup": float(summary["warm_vs_cold_speedup"]),
            }
        )
    return rows


def _load_preload_modes(mapping: dict[str, Path]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for mode, path in sorted(mapping.items()):
        payload = json.loads(path.read_text(encoding="utf-8"))
        workloads = payload["summary"]["workloads"]
        for workload_id, metrics in sorted(workloads.items()):
            rows.append(
                {
                    "mode": mode,
                    "workload_id": workload_id,
                    "report_path": str(path),
                    "first_request_latency_ms": float(metrics["first_request_latency_ms"]),
                    "followup_request_latency_ms": float(metrics["followup_request_latency_ms"]),
                    "speedup_followup_vs_first": float(metrics["speedup_followup_vs_first"]),
                }
            )
    return rows


def write_inventory(
    *,
    output_dir: Path,
    cache_runs: list[dict[str, object]],
    preload_modes: list[dict[str, object]],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "cache_runs": cache_runs,
        "preload_modes": preload_modes,
    }
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output_dir / "cache_runs.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(
            handle,
            fieldnames=[
                "stage_id",
                "status",
                "baseline_cache_state",
                "baseline_latency_ms",
                "best_cache_state",
                "best_latency_ms",
                "best_speedup_vs_baseline",
                "warm_vs_cold_speedup",
                "report_path",
            ],
        )
        writer.writeheader()
        writer.writerows(cache_runs)
    with (output_dir / "preload_modes.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(
            handle,
            fieldnames=[
                "mode",
                "workload_id",
                "first_request_latency_ms",
                "followup_request_latency_ms",
                "speedup_followup_vs_first",
                "report_path",
            ],
        )
        writer.writeheader()
        writer.writerows(preload_modes)

    lines = ["# Cache and Preload Benchmark Inventory", "", "## Cache Benchmarks", ""]
    for row in cache_runs:
        lines.append(
            f"- `{row['stage_id']}` status=`{row['status']}` best=`{row['best_cache_state']}` "
            f"best_speedup_vs_baseline=`{row['best_speedup_vs_baseline']:.6f}` "
            f"warm_vs_cold=`{row['warm_vs_cold_speedup']:.6f}`"
        )
    lines.extend(["", "## Preload Modes", ""])
    for row in preload_modes:
        lines.append(
            f"- `{row['mode']}` workload=`{row['workload_id']}` first=`{row['first_request_latency_ms']}` "
            f"followup=`{row['followup_request_latency_ms']}` "
            f"followup_vs_first=`{row['speedup_followup_vs_first']:.6f}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cache-report", action="append", default=[])
    parser.add_argument("--preload-report", action="append", default=[])
    args = parser.parse_args(argv)

    cache_mapping = _parse_mapping_arg(args.cache_report)
    preload_mapping = _parse_mapping_arg(args.preload_report)
    cache_runs = _load_cache_runs(cache_mapping)
    preload_modes = _load_preload_modes(preload_mapping)
    write_inventory(output_dir=args.output_dir, cache_runs=cache_runs, preload_modes=preload_modes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
