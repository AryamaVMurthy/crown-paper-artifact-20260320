#!/usr/bin/env python3
"""Run the calibrated Gemma1B resident-window scheduler against baselines."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.run_live_device_gemma1b_cpu_cache_resident_service import (
    DEFAULT_CACHE_DIR,
    DEFAULT_MAX_NUM_TOKENS,
    DEFAULT_MAX_OUTPUT_TOKENS,
    DEFAULT_PROMPT,
    _run_mode,
)


def _load_resident_window_controller_class():
    module_path = REPO_ROOT / "scheduler" / "resident_window_controller.py"
    spec = importlib.util.spec_from_file_location("resident_window_controller", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.ResidentWindowController


def build_scheduler_summary(
    *,
    recommendation,
    modes: list[dict[str, object]],
) -> dict[str, object]:
    rows_by_mode = {str(row["mode"]): row for row in modes}
    selected_mode = rows_by_mode[recommendation.recommended_policy]
    nocache_mode = rows_by_mode["nocache"]
    alternative_mode_id = (
        "preloaded_warm" if recommendation.recommended_policy == "cold_then_warm" else "cold_then_warm"
    )
    alternative_mode = rows_by_mode[alternative_mode_id]
    selected_total = float(selected_mode["total_with_preload_latency_ms"])
    nocache_total = float(nocache_mode["total_with_preload_latency_ms"])
    alternative_total = float(alternative_mode["total_with_preload_latency_ms"])
    return {
        "status": "pass" if all(str(row["status"]) == "pass" for row in modes) else "fail",
        "request_count": int(recommendation.request_count),
        "num_cpu_threads": recommendation.num_cpu_threads,
        "recommended_policy": recommendation.recommended_policy,
        "predicted_speedup_vs_nocache": float(recommendation.recommended_speedup_vs_nocache),
        "lease_action": recommendation.lease_action,
        "lease_margin_ms": float(recommendation.lease_margin_ms),
        "lease_horizon_requests": int(recommendation.lease_horizon_requests),
        "reuse_horizon_requests": float(recommendation.reuse_horizon_requests),
        "measured_selected_total_latency_ms": selected_total,
        "measured_nocache_total_latency_ms": nocache_total,
        "measured_alternative_total_latency_ms": alternative_total,
        "measured_speedup_vs_nocache": nocache_total / selected_total,
        "measured_speedup_vs_alternative": alternative_total / selected_total,
        "source_report_path": recommendation.source_report_path,
    }


def write_report(*, output_dir: Path, recommendation, modes: list[dict[str, object]], summary: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "recommendation": {
            "request_count": recommendation.request_count,
            "num_cpu_threads": recommendation.num_cpu_threads,
            "recommended_policy": recommendation.recommended_policy,
            "recommended_speedup_vs_nocache": recommendation.recommended_speedup_vs_nocache,
            "lease_action": recommendation.lease_action,
            "lease_margin_ms": recommendation.lease_margin_ms,
            "lease_horizon_requests": recommendation.lease_horizon_requests,
            "reuse_horizon_requests": recommendation.reuse_horizon_requests,
            "recommended_total_latency_ms": recommendation.recommended_total_latency_ms,
            "nocache_total_latency_ms": recommendation.nocache_total_latency_ms,
            "source_report_path": recommendation.source_report_path,
        },
        "modes": modes,
        "summary": summary,
    }
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Gemma1B Resident-Window Scheduler",
        "",
        f"- request count: `{summary['request_count']}`",
        f"- num cpu threads: `{summary['num_cpu_threads']}`",
        f"- recommended policy: `{summary['recommended_policy']}`",
        f"- lease action: `{summary['lease_action']}`",
        f"- lease margin ms: `{summary['lease_margin_ms']}`",
        f"- lease horizon requests: `{summary['lease_horizon_requests']}`",
        f"- predicted speedup vs nocache: `{summary['predicted_speedup_vs_nocache']:.6f}`",
        f"- measured speedup vs nocache: `{summary['measured_speedup_vs_nocache']:.6f}`",
        f"- measured speedup vs alternative: `{summary['measured_speedup_vs_alternative']:.6f}`",
        f"- source report path: `{summary['source_report_path']}`",
        "",
        "| mode | status | measured_total_latency_ms | total_with_preload_latency_ms | mean_request_latency_ms |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in modes:
        lines.append(
            f"| {row['mode']} | {row['status']} | {row['measured_total_latency_ms']} | "
            f"{row['total_with_preload_latency_ms']} | {row['mean_request_latency_ms']} |"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--surface-path",
        type=Path,
        default=REPO_ROOT / "docs" / "reports" / "gemma1b_cpu_service_optimization_surface_20260317" / "surface.json",
    )
    parser.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--request-count", required=True, type=int)
    parser.add_argument("--num-cpu-threads", type=int, default=None)
    parser.add_argument("--max-num-tokens", type=int, default=DEFAULT_MAX_NUM_TOKENS)
    parser.add_argument("--max-output-tokens", type=int, default=DEFAULT_MAX_OUTPUT_TOKENS)
    args = parser.parse_args(argv)

    controller_cls = _load_resident_window_controller_class()
    controller = controller_cls.from_surface_path(args.surface_path)
    recommendation = controller.recommend(
        request_count=args.request_count,
        num_cpu_threads=args.num_cpu_threads,
    )
    compared_modes = ["nocache", recommendation.recommended_policy]
    alternative_mode = "preloaded_warm" if recommendation.recommended_policy == "cold_then_warm" else "cold_then_warm"
    if alternative_mode not in compared_modes:
        compared_modes.append(alternative_mode)

    modes = [
        _run_mode(
            mode=mode,
            output_dir=args.output_dir,
            request_count=args.request_count,
            cache_dir=args.cache_dir,
            prompt=args.prompt,
            num_cpu_threads=args.num_cpu_threads,
            max_num_tokens=args.max_num_tokens,
            max_output_tokens=args.max_output_tokens,
        )
        for mode in compared_modes
    ]
    summary = build_scheduler_summary(recommendation=recommendation, modes=modes)
    write_report(output_dir=args.output_dir, recommendation=recommendation, modes=modes, summary=summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
