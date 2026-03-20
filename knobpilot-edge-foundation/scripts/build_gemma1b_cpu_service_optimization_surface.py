#!/usr/bin/env python3
"""Aggregate Gemma1B CPU cache-resident service reports into an optimization surface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def _load_summary(report_path: Path) -> dict[str, object]:
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    summary = payload.get("summary")
    if not isinstance(summary, dict):
        raise ValueError(f"Report {report_path} is missing a summary object")
    required = {
        "request_count",
        "nocache_total_latency_ms",
        "cold_then_warm_total_latency_ms",
        "preloaded_warm_measured_total_latency_ms",
        "preloaded_warm_total_with_preload_latency_ms",
        "cold_then_warm_speedup_vs_nocache",
        "preloaded_warm_speedup_vs_nocache_measured_only",
        "preloaded_warm_speedup_vs_nocache_including_preload",
    }
    missing = sorted(required - set(summary))
    if missing:
        raise ValueError(f"Report {report_path} is missing summary keys: {', '.join(missing)}")
    return {
        "report_path": str(report_path),
        "request_count": int(summary["request_count"]),
        "num_cpu_threads": summary.get("num_cpu_threads"),
        "nocache_total_latency_ms": float(summary["nocache_total_latency_ms"]),
        "cold_then_warm_total_latency_ms": float(summary["cold_then_warm_total_latency_ms"]),
        "preloaded_warm_measured_total_latency_ms": float(summary["preloaded_warm_measured_total_latency_ms"]),
        "preloaded_warm_total_with_preload_latency_ms": float(summary["preloaded_warm_total_with_preload_latency_ms"]),
        "cold_then_warm_speedup_vs_nocache": float(summary["cold_then_warm_speedup_vs_nocache"]),
        "preloaded_warm_speedup_vs_nocache_measured_only": float(summary["preloaded_warm_speedup_vs_nocache_measured_only"]),
        "preloaded_warm_speedup_vs_nocache_including_preload": float(summary["preloaded_warm_speedup_vs_nocache_including_preload"]),
    }


def build_surface(report_paths: list[Path]) -> dict[str, object]:
    rows = [_load_summary(path) for path in report_paths]
    if not rows:
        raise ValueError("No report paths were provided")
    best = max(rows, key=lambda row: row["preloaded_warm_speedup_vs_nocache_including_preload"])
    return {
        "status": "pass",
        "row_count": len(rows),
        "best_report_path": best["report_path"],
        "best_request_count": best["request_count"],
        "best_num_cpu_threads": best["num_cpu_threads"],
        "best_preload_inclusive_speedup": best["preloaded_warm_speedup_vs_nocache_including_preload"],
        "rows": rows,
    }


def write_surface(*, output_dir: Path, surface: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "surface.json").write_text(
        json.dumps(surface, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Gemma1B CPU Cache-Resident Service Optimization Surface",
        "",
        f"- row count: `{surface['row_count']}`",
        f"- best request count: `{surface['best_request_count']}`",
        f"- best num cpu threads: `{surface['best_num_cpu_threads']}`",
        f"- best preload-inclusive speedup: `{surface['best_preload_inclusive_speedup']:.6f}`",
        "",
        "| request_count | num_cpu_threads | cold_then_warm_speedup | preloaded_measured_speedup | preloaded_including_preload_speedup | report_path |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in sorted(surface["rows"], key=lambda item: (item["request_count"], str(item["num_cpu_threads"]))):
        lines.append(
            f"| {row['request_count']} | {row['num_cpu_threads']} | "
            f"{row['cold_then_warm_speedup_vs_nocache']:.6f} | "
            f"{row['preloaded_warm_speedup_vs_nocache_measured_only']:.6f} | "
            f"{row['preloaded_warm_speedup_vs_nocache_including_preload']:.6f} | "
            f"{row['report_path']} |"
        )
    (output_dir / "surface.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("report_paths", nargs="+", type=Path)
    args = parser.parse_args(argv)
    surface = build_surface(args.report_paths)
    write_surface(output_dir=args.output_dir, surface=surface)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
