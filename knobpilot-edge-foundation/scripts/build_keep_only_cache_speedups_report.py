#!/usr/bin/env python3
"""Build a keep-only summary of significant cache-aware speedups."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def build_keep_only_cache_speedups_report(
    *,
    resident_holdout_path: Path,
    service_surface_path: Path,
    knob_inventory_path: Path,
    promotion_threshold: float = 1.10,
) -> dict[str, object]:
    resident_holdout = json.loads(resident_holdout_path.read_text(encoding="utf-8"))
    service_surface = json.loads(service_surface_path.read_text(encoding="utf-8"))
    knob_inventory = json.loads(knob_inventory_path.read_text(encoding="utf-8"))

    rows: list[dict[str, object]] = []
    summary = resident_holdout["summary"]
    rows.append(
        {
            "category": "service_window",
            "signal_id": "gemma1b_cpu_cold_then_warm_vs_nocache",
            "speedup": round(float(summary["cold_then_warm_speedup_vs_nocache"]["mean"]), 6),
            "source_path": _display_path(resident_holdout_path),
            "keep": float(summary["cold_then_warm_speedup_vs_nocache"]["mean"]) >= promotion_threshold,
            "note": "Repeated Gemma1B CPU requests with preserved cache state.",
        }
    )
    rows.append(
        {
            "category": "service_window",
            "signal_id": "gemma1b_cpu_preloaded_warm_vs_nocache_including_preload",
            "speedup": round(
                float(summary["preloaded_warm_speedup_vs_nocache_including_preload"]["mean"]),
                6,
            ),
            "source_path": _display_path(resident_holdout_path),
            "keep": float(summary["preloaded_warm_speedup_vs_nocache_including_preload"]["mean"])
            >= promotion_threshold,
            "note": "Repeated Gemma1B CPU requests with one explicit preload included in cost.",
        }
    )
    rows.append(
        {
            "category": "service_window",
            "signal_id": "gemma1b_cpu_best_preload_window_vs_nocache",
            "speedup": round(float(service_surface["best_preload_inclusive_speedup"]), 6),
            "source_path": _display_path(service_surface_path),
            "keep": float(service_surface["best_preload_inclusive_speedup"]) >= promotion_threshold,
            "note": (
                "Best measured Gemma1B CPU resident service window across request-count tuning; "
                f"best_request_count={service_surface['best_request_count']}, "
                f"best_num_cpu_threads={service_surface['best_num_cpu_threads']}."
            ),
        }
    )

    for row in knob_inventory["summary"]:
        speedup = float(row["best_speedup_vs_baseline"])
        rows.append(
            {
                "category": str(row["category"]),
                "signal_id": f"{row['category']}_best_point",
                "speedup": round(speedup, 6),
                "source_path": str(Path(row["report_path"])),
                "keep": speedup >= promotion_threshold,
                "note": f"{row['category']} best measured point with latency_ms={row['best_latency_ms']}.",
            }
        )

    kept_rows = [row for row in rows if bool(row["keep"])]
    kept_rows.sort(key=lambda row: float(row["speedup"]), reverse=True)
    return {
        "rows": kept_rows,
        "summary": {
            "promotion_threshold": promotion_threshold,
            "kept_count": len(kept_rows),
            "top_signal_id": None if not kept_rows else kept_rows[0]["signal_id"],
            "top_speedup": None if not kept_rows else kept_rows[0]["speedup"],
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Keep-Only Cache Speedups",
        "",
        f"- promotion threshold: `{report['summary']['promotion_threshold']}`",
        f"- kept count: `{report['summary']['kept_count']}`",
        f"- top signal id: `{report['summary']['top_signal_id']}`",
        f"- top speedup: `{report['summary']['top_speedup']}`",
        "",
        "| category | signal_id | speedup | source_path | note |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['category']} | {row['signal_id']} | {row['speedup']} | "
            f"{row['source_path']} | {row['note']} |"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    report = build_keep_only_cache_speedups_report(
        resident_holdout_path=REPO_ROOT
        / "docs"
        / "reports"
        / "gemma1b_cpu_cache_resident_service_holdout_20260317"
        / "holdout_report.json",
        service_surface_path=REPO_ROOT
        / "docs"
        / "reports"
        / "gemma1b_cpu_service_optimization_surface_20260317"
        / "surface.json",
        knob_inventory_path=REPO_ROOT
        / "docs"
        / "reports"
        / "gemma1b_knob_inventory_20260317"
        / "report.json",
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
