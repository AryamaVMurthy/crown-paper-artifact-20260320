#!/usr/bin/env python3
"""Build a support-drift report from live cache sweep evidence."""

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


def _classify_lane(rows: list[dict[str, object]]) -> tuple[str, str]:
    cold = next(row for row in rows if str(row["cache_state"]) == "cold_cache")
    warm = next(row for row in rows if str(row["cache_state"]) == "warm_cache")
    cold_cache = dict(cold.get("metadata", {})).get("cache", {})
    warm_cache = dict(warm.get("metadata", {})).get("cache", {})
    cold_dir = str(cold_cache.get("cache_dir", ""))
    warm_dir = str(warm_cache.get("cache_dir", ""))
    cache_dir_configured = cold_dir not in {"", ":nocache"} and warm_dir not in {"", ":nocache"}
    cold_build = bool(cold_cache.get("cache_build_detected", False))
    warm_load = bool(warm_cache.get("cache_load_detected", False))
    if cold["status"] == "pass" and warm["status"] == "pass" and cold_build and warm_load:
        return (
            "observable_cache_supported",
            "runtime accepted cache configuration and emitted both build/load markers",
        )
    if cache_dir_configured and not cold_build and not warm_load:
        return (
            "accepted_but_opaque",
            "runtime accepted cache_dir but emitted neither cache-build nor cache-load markers",
        )
    return (
        "explicit_failure",
        "lane did not satisfy the expected cache evidence contract",
    )


def build_support_drift_report(report_paths: tuple[Path, ...]) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for report_path in report_paths:
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        summary = payload["summary"]
        report_rows = payload["rows"]
        lane_id = report_path.parent.name.removesuffix("_cache_sweep_20260317").removesuffix("_cache_sweep_20260316")
        classification, interpretation = _classify_lane(report_rows)
        rows.append(
            {
                "lane_id": lane_id,
                "report_path": _display_path(report_path),
                "summary_status": str(summary["status"]),
                "best_cache_state": str(summary["best_cache_state"]),
                "best_speedup_vs_baseline": round(float(summary["best_speedup_vs_baseline"]), 6),
                "warm_vs_cold_speedup": round(float(summary["warm_vs_cold_speedup"]), 6),
                "classification": classification,
                "interpretation": interpretation,
            }
        )

    rows.sort(key=lambda row: row["lane_id"])
    accepted_but_opaque = sum(row["classification"] == "accepted_but_opaque" for row in rows)
    observable = sum(row["classification"] == "observable_cache_supported" for row in rows)
    summary = {
        "lane_count": len(rows),
        "observable_cache_supported_count": observable,
        "accepted_but_opaque_count": accepted_but_opaque,
        "explicit_failure_count": sum(row["classification"] == "explicit_failure" for row in rows),
        "silent_invalid_config_detected": accepted_but_opaque > 0,
        "headline_case": next(
            (
                row["lane_id"]
                for row in rows
                if row["classification"] == "accepted_but_opaque"
            ),
            None,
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
        "# Support Drift Report",
        "",
        f"- lane count: `{summary['lane_count']}`",
        f"- observable cache supported count: `{summary['observable_cache_supported_count']}`",
        f"- accepted but opaque count: `{summary['accepted_but_opaque_count']}`",
        f"- explicit failure count: `{summary['explicit_failure_count']}`",
        f"- silent invalid config detected: `{summary['silent_invalid_config_detected']}`",
        f"- headline case: `{summary['headline_case']}`",
        "",
        "| lane_id | summary_status | best_cache_state | best_speedup_vs_baseline | warm_vs_cold_speedup | classification | interpretation | report_path |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['lane_id']} | {row['summary_status']} | {row['best_cache_state']} | "
            f"{row['best_speedup_vs_baseline']} | {row['warm_vs_cold_speedup']} | "
            f"{row['classification']} | {row['interpretation']} | {row['report_path']} |"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    report = build_support_drift_report(
        (
            REPO_ROOT / "docs" / "reports" / "fastvlm_cpu_cache_sweep_20260317" / "report.json",
            REPO_ROOT / "docs" / "reports" / "fastvlm_npu_cache_sweep_20260317" / "report.json",
            REPO_ROOT / "docs" / "reports" / "gemma1b_cpu_cache_sweep_20260317" / "report.json",
            REPO_ROOT / "docs" / "reports" / "gemma1b_npu_cache_sweep_20260317" / "report.json",
            REPO_ROOT / "docs" / "reports" / "gemma270_cpu_cache_sweep_20260316" / "report.json",
            REPO_ROOT / "docs" / "reports" / "gemma270_npu_cache_sweep_20260316" / "report.json",
        )
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
