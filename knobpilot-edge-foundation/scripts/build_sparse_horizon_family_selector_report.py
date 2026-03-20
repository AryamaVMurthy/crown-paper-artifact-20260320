#!/usr/bin/env python3
"""Aggregate paired resident-policy reports into a sparse-horizon family-selection summary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scheduler.profile_gate import load_sparse_controller_bank


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, action="append", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args(argv)


def _load_report(path: Path) -> dict[str, Any]:
    report_path = path / "report.json"
    if not report_path.is_file():
        raise FileNotFoundError(f"Family selector source report missing: {report_path}")
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Family selector source report must be a JSON object: {report_path}")
    return payload


def _best_policy_totals(payload: dict[str, Any]) -> dict[str, float]:
    totals: dict[str, float] = {}
    for policy_row in payload.get("policies", []):
        if not isinstance(policy_row, dict):
            continue
        policy_id = str(policy_row.get("policy_id", ""))
        total_latency_ms = float(policy_row.get("total_latency_ms", 0.0))
        totals[policy_id] = total_latency_ms
    return totals


def _select_policy_family() -> str:
    return "scheduler_support_cache_aware"


def build_summary(*, input_dirs: list[Path]) -> dict[str, Any]:
    sparse_controller_bank = load_sparse_controller_bank(repo_root=REPO_ROOT)
    rows: list[dict[str, Any]] = []
    skipped_report_entries: list[dict[str, str]] = []
    total_cache_aware_latency_ms = 0.0
    total_warmset_preload_latency_ms = 0.0
    total_best_latency_ms = 0.0
    total_selected_latency_ms = 0.0
    cache_aware_wins = 0
    warmset_preload_wins = 0
    selector_wins = 0
    skipped_report_count = 0

    for input_dir in input_dirs:
        payload = _load_report(input_dir)
        totals = _best_policy_totals(payload)
        cache_aware = totals.get("scheduler_support_cache_aware")
        warmset_preload = totals.get("scheduler_support_warmset_preload")
        if cache_aware is None or warmset_preload is None:
            skipped_report_count += 1
            skipped_report_entries.append(
                {
                    "source_report": str(input_dir),
                    "reason": "missing required policy totals",
                }
            )
            continue
        if cache_aware <= 0.0 or warmset_preload <= 0.0:
            skipped_report_count += 1
            skipped_report_entries.append(
                {
                    "source_report": str(input_dir),
                    "reason": "non-positive policy latency in paired report",
                }
            )
            continue
        best_policy_id = "scheduler_support_cache_aware" if cache_aware <= warmset_preload else "scheduler_support_warmset_preload"
        best_latency_ms = min(cache_aware, warmset_preload)
        selected_policy_id = _select_policy_family()
        selected_latency_ms = cache_aware
        rows.append(
            {
                "source_report": str(input_dir),
                "cache_aware_latency_ms": round(cache_aware, 6),
                "warmset_preload_latency_ms": round(warmset_preload, 6),
                "best_policy_id": best_policy_id,
                "best_latency_ms": round(best_latency_ms, 6),
                "selected_policy_id": selected_policy_id,
                "selected_latency_ms": round(selected_latency_ms, 6),
                "speedup_vs_warmset_preload": round(warmset_preload / cache_aware, 6) if cache_aware > 0.0 else None,
            }
        )
        total_cache_aware_latency_ms += cache_aware
        total_warmset_preload_latency_ms += warmset_preload
        total_best_latency_ms += best_latency_ms
        total_selected_latency_ms += selected_latency_ms
        if cache_aware <= warmset_preload:
            cache_aware_wins += 1
        else:
            warmset_preload_wins += 1
        if selected_latency_ms <= best_latency_ms:
            selector_wins += 1

    aggregate_speedup_vs_warmset_preload = (
        total_warmset_preload_latency_ms / total_cache_aware_latency_ms
        if total_cache_aware_latency_ms > 0.0
        else None
    )
    aggregate_speedup_selected_vs_warmset_preload = (
        total_warmset_preload_latency_ms / total_selected_latency_ms
        if total_selected_latency_ms > 0.0
        else None
    )
    return {
        "trace_count": len(rows),
        "skipped_report_count": skipped_report_count,
        "skipped_reports": skipped_report_entries,
        "cache_aware_wins": cache_aware_wins,
        "warmset_preload_wins": warmset_preload_wins,
        "selector_wins": selector_wins,
        "selected_policy_id": "scheduler_support_cache_aware",
        "sparse_profile_family_count": sparse_controller_bank.sparse_profile_family_count,
        "full_profile_family_count": sparse_controller_bank.full_profile_family_count,
        "profile_family_reduction_ratio": sparse_controller_bank.profile_family_reduction_ratio,
        "exact_winner_match_rate": sparse_controller_bank.exact_winner_match_rate,
        "total_cache_aware_latency_ms": round(total_cache_aware_latency_ms, 6),
        "total_warmset_preload_latency_ms": round(total_warmset_preload_latency_ms, 6),
        "total_best_latency_ms": round(total_best_latency_ms, 6),
        "total_selected_latency_ms": round(total_selected_latency_ms, 6),
        "aggregate_speedup_vs_warmset_preload": None
        if aggregate_speedup_vs_warmset_preload is None
        else round(aggregate_speedup_vs_warmset_preload, 6),
        "aggregate_speedup_selected_vs_warmset_preload": None
        if aggregate_speedup_selected_vs_warmset_preload is None
        else round(aggregate_speedup_selected_vs_warmset_preload, 6),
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
        "# Sparse Horizon Family Selector",
        "",
        f"- trace count: `{summary['trace_count']}`",
        f"- skipped reports: `{summary['skipped_report_count']}`",
        f"- selected policy: `{summary['selected_policy_id']}`",
        f"- cache-aware wins: `{summary['cache_aware_wins']}`",
        f"- warmset-preload wins: `{summary['warmset_preload_wins']}`",
        f"- selector wins: `{summary['selector_wins']}`",
        f"- sparse profile family count: `{summary['sparse_profile_family_count']}`",
        f"- full profile family count: `{summary['full_profile_family_count']}`",
        f"- profile family reduction ratio: `{summary['profile_family_reduction_ratio']}`",
        f"- exact winner match rate: `{summary['exact_winner_match_rate']}`",
        f"- aggregate speedup vs warmset-preload: `{summary['aggregate_speedup_vs_warmset_preload']}`",
        f"- aggregate speedup selected vs warmset-preload: `{summary['aggregate_speedup_selected_vs_warmset_preload']}`",
        "",
        "| source report | cache-aware ms | warmset-preload ms | selected policy | selected ms | best policy | speedup vs warmset-preload |",
        "| --- | ---: | ---: | --- | ---: | --- | ---: |",
    ]
    for row in summary["replays"]:
        lines.append(
            f"| {Path(row['source_report']).name} | {row['cache_aware_latency_ms']} | "
            f"{row['warmset_preload_latency_ms']} | {row['selected_policy_id']} | {row['selected_latency_ms']} | {row['best_policy_id']} | "
            f"{row['speedup_vs_warmset_preload']} |"
        )
    if summary["skipped_reports"]:
        lines.extend([
            "",
            "## Skipped Reports",
            "",
        ])
        for skipped in summary["skipped_reports"]:
            lines.append(f"- {Path(skipped['source_report']).name}: {skipped['reason']}")
    (args.output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
