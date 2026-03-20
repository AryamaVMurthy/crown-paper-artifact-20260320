#!/usr/bin/env python3
"""Measure one preloaded Gemma1B CPU warm service window on device."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import _adb_reset_dir, _run_gemma1b_cpu


DEFAULT_CACHE_DIR = "/data/local/tmp/litert_matrix_20260314/cache/gemma1b_cpu_preloaded_window"
DEFAULT_PROMPT = "Reply exactly with OK."
DEFAULT_REQUEST_COUNT = 64
DEFAULT_MAX_NUM_TOKENS = 24
DEFAULT_MAX_OUTPUT_TOKENS = 4


def build_summary(
    *,
    request_count: int,
    num_cpu_threads: int | None,
    max_num_tokens: int,
    max_output_tokens: int,
    preload_latency_ms: float,
    measured_total_latency_ms: float,
    baseline_summary: dict[str, object] | None,
) -> dict[str, object]:
    summary: dict[str, object] = {
        "status": "pass",
        "request_count": request_count,
        "num_cpu_threads": num_cpu_threads,
        "max_num_tokens": max_num_tokens,
        "max_output_tokens": max_output_tokens,
        "preload_latency_ms": preload_latency_ms,
        "measured_total_latency_ms": measured_total_latency_ms,
        "total_with_preload_latency_ms": measured_total_latency_ms + preload_latency_ms,
    }
    if baseline_summary is None:
        return summary
    baseline_total = float(baseline_summary["preloaded_warm_total_with_preload_latency_ms"])
    baseline_nocache = float(baseline_summary["nocache_total_latency_ms"])
    current_total = float(summary["total_with_preload_latency_ms"])
    summary["speedup_vs_baseline_preloaded_warm"] = baseline_total / current_total
    summary["speedup_vs_baseline_nocache"] = baseline_nocache / current_total
    summary["baseline_request_count"] = int(baseline_summary["request_count"])
    summary["baseline_num_cpu_threads"] = baseline_summary.get("num_cpu_threads")
    summary["baseline_max_num_tokens"] = baseline_summary.get("max_num_tokens")
    summary["baseline_max_output_tokens"] = baseline_summary.get("max_output_tokens")
    return summary


def write_report(
    *,
    output_dir: Path,
    summary: dict[str, object],
    preload: dict[str, object],
    runs: list[dict[str, object]],
    baseline_summary: dict[str, object] | None,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "summary": summary,
        "preload": preload,
        "runs": runs,
        "baseline_summary": baseline_summary,
    }
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Gemma1B CPU Preloaded Warm Window",
        "",
        f"- request count: `{summary['request_count']}`",
        f"- num cpu threads: `{summary['num_cpu_threads']}`",
        f"- max num tokens: `{summary['max_num_tokens']}`",
        f"- max output tokens: `{summary['max_output_tokens']}`",
        f"- preload latency ms: `{summary['preload_latency_ms']}`",
        f"- measured total latency ms: `{summary['measured_total_latency_ms']}`",
        f"- total with preload latency ms: `{summary['total_with_preload_latency_ms']}`",
    ]
    if baseline_summary is not None:
        lines.extend(
            [
                f"- speedup vs baseline preloaded-warm: `{summary['speedup_vs_baseline_preloaded_warm']:.6f}`",
                f"- speedup vs baseline nocache: `{summary['speedup_vs_baseline_nocache']:.6f}`",
            ]
        )
    lines.extend(
        [
            "",
            f"- preload response text: `{preload['response_text']}`",
            f"- preload log path: `{preload['log_path']}`",
            "",
            "| run_index | latency_ms | response_text | log_path |",
            "| --- | --- | --- | --- |",
        ]
    )
    for row in runs:
        lines.append(f"| {row['run_index']} | {row['latency_ms']} | {row['response_text']} | {row['log_path']} |")
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _normalize_row(*, run_index: int, result) -> dict[str, object]:
    return {
        "run_index": run_index,
        "status": result.status,
        "latency_ms": float(result.latency_ms),
        "response_text": str(result.response_text or ""),
        "log_path": str(result.log_path),
        "cache": dict(result.metadata.get("cache", {})),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--request-count", type=int, default=DEFAULT_REQUEST_COUNT)
    parser.add_argument("--num-cpu-threads", type=int, default=8)
    parser.add_argument("--max-num-tokens", type=int, default=DEFAULT_MAX_NUM_TOKENS)
    parser.add_argument("--max-output-tokens", type=int, default=DEFAULT_MAX_OUTPUT_TOKENS)
    parser.add_argument("--baseline-report", type=Path, default=None)
    args = parser.parse_args(argv)

    if args.request_count <= 0:
        raise ValueError(f"request-count must be positive, got {args.request_count}")
    if args.max_num_tokens <= 0:
        raise ValueError(f"max-num-tokens must be positive, got {args.max_num_tokens}")
    if args.max_output_tokens <= 0:
        raise ValueError(f"max-output-tokens must be positive, got {args.max_output_tokens}")

    output_dir = Path(args.output_dir)
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    _adb_reset_dir(args.cache_dir, log_path=logs_dir / "cache_reset.log")

    preload_result = _run_gemma1b_cpu(
        log_path=logs_dir / "preload.log",
        prompt=args.prompt,
        max_num_tokens=args.max_num_tokens,
        max_output_tokens=args.max_output_tokens,
        cache_dir=args.cache_dir,
        num_cpu_threads=args.num_cpu_threads,
    )
    preload = _normalize_row(run_index=0, result=preload_result)
    runs: list[dict[str, object]] = []
    for run_index in range(1, args.request_count + 1):
        result = _run_gemma1b_cpu(
            log_path=logs_dir / f"request_{run_index:02d}.log",
            prompt=args.prompt,
            max_num_tokens=args.max_num_tokens,
            max_output_tokens=args.max_output_tokens,
            cache_dir=args.cache_dir,
            num_cpu_threads=args.num_cpu_threads,
        )
        runs.append(_normalize_row(run_index=run_index, result=result))
    measured_total_latency_ms = sum(float(row["latency_ms"]) for row in runs)

    baseline_summary = None
    if args.baseline_report is not None:
        baseline_payload = json.loads(args.baseline_report.read_text(encoding="utf-8"))
        baseline_summary = dict(baseline_payload["summary"])

    summary = build_summary(
        request_count=args.request_count,
        num_cpu_threads=args.num_cpu_threads,
        max_num_tokens=args.max_num_tokens,
        max_output_tokens=args.max_output_tokens,
        preload_latency_ms=float(preload["latency_ms"]),
        measured_total_latency_ms=measured_total_latency_ms,
        baseline_summary=baseline_summary,
    )
    write_report(
        output_dir=output_dir,
        summary=summary,
        preload=preload,
        runs=runs,
        baseline_summary=baseline_summary,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
