#!/usr/bin/env python3
"""Aggregate recorded preload-gate replay outputs into one summary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, action="append", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args(argv)


def _load_report(path: Path) -> dict[str, Any]:
    report_path = path / "report.json"
    if not report_path.is_file():
        raise FileNotFoundError(f"Replay report missing: {report_path}")
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Replay report must contain a JSON object: {report_path}")
    return payload


def build_summary(*, input_dirs: list[Path]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    total_baseline_latency_ms = 0.0
    total_counterfactual_latency_ms = 0.0
    total_suppressed_preload_count = 0

    for input_dir in input_dirs:
        payload = _load_report(input_dir)
        baseline = float(payload["baseline_total_latency_ms"])
        counterfactual = float(payload["counterfactual_total_latency_ms"])
        rows.append(
            {
                "source_report": str(input_dir),
                "policy_id": str(payload.get("policy_id", "")),
                "baseline_total_latency_ms": round(baseline, 6),
                "counterfactual_total_latency_ms": round(counterfactual, 6),
                "speedup_vs_baseline": payload.get("speedup_vs_baseline"),
                "suppressed_preload_count": int(payload.get("suppressed_preload_count", 0)),
            }
        )
        total_baseline_latency_ms += baseline
        total_counterfactual_latency_ms += counterfactual
        total_suppressed_preload_count += int(payload.get("suppressed_preload_count", 0))

    speedup_vs_baseline = (
        total_baseline_latency_ms / total_counterfactual_latency_ms
        if total_counterfactual_latency_ms > 0.0
        else None
    )
    return {
        "trace_count": len(rows),
        "total_baseline_latency_ms": round(total_baseline_latency_ms, 6),
        "total_counterfactual_latency_ms": round(total_counterfactual_latency_ms, 6),
        "speedup_vs_baseline": None if speedup_vs_baseline is None else round(speedup_vs_baseline, 6),
        "suppressed_preload_count": total_suppressed_preload_count,
        "replays": rows,
    }


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    summary = build_summary(input_dirs=list(args.input_dir))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Preload Gate Replay Summary",
        "",
        f"- trace count: `{summary['trace_count']}`",
        f"- total baseline latency ms: `{summary['total_baseline_latency_ms']}`",
        f"- total counterfactual latency ms: `{summary['total_counterfactual_latency_ms']}`",
        f"- overall speedup: `{summary['speedup_vs_baseline']}`",
        f"- suppressed preload count: `{summary['suppressed_preload_count']}`",
        "",
        "| source report | policy id | baseline ms | counterfactual ms | speedup | suppressed preloads |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for row in summary["replays"]:
        lines.append(
            f"| {Path(row['source_report']).name} | {row['policy_id']} | "
            f"{row['baseline_total_latency_ms']} | {row['counterfactual_total_latency_ms']} | "
            f"{row['speedup_vs_baseline']} | {row['suppressed_preload_count']} |"
        )
    (args.output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
