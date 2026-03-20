#!/usr/bin/env python3
"""Measure a cache-resident Gemma270 CPU control service on device."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import _adb_reset_dir, _run_gemma270_cpu


DEFAULT_CACHE_DIR = "/data/local/tmp/litert_matrix_20260314/cache/gemma270_cpu_service"
DEFAULT_PROMPT = "Reply exactly with OK."
DEFAULT_REQUEST_COUNT = 8
DEFAULT_MAX_NUM_TOKENS = 32
DEFAULT_MAX_OUTPUT_TOKENS = 4


def _normalize_run_row(*, run_index: int, mode: str, result) -> dict[str, object]:
    metadata = dict(result.metadata)
    return {
        "run_index": run_index,
        "mode": mode,
        "status": result.status,
        "latency_ms": float(result.latency_ms),
        "response_text": str(result.response_text or ""),
        "log_path": str(result.log_path),
        "cache": metadata.get("cache", {}),
    }


def _run_mode(
    *,
    mode: str,
    output_dir: Path,
    request_count: int,
    cache_dir: str,
    prompt: str,
    num_cpu_threads: int | None,
    max_num_tokens: int,
    max_output_tokens: int,
) -> dict[str, object]:
    logs_dir = output_dir / "logs" / mode
    logs_dir.mkdir(parents=True, exist_ok=True)
    preload_row: dict[str, object] | None = None
    rows: list[dict[str, object]] = []

    if mode == "nocache":
        for run_index in range(1, request_count + 1):
            result = _run_gemma270_cpu(
                log_path=logs_dir / f"request_{run_index:02d}.log",
                prompt=prompt,
                max_num_tokens=max_num_tokens,
                max_output_tokens=max_output_tokens,
                disable_cache=True,
                num_cpu_threads=num_cpu_threads,
            )
            rows.append(_normalize_run_row(run_index=run_index, mode=mode, result=result))
    elif mode == "cold_then_warm":
        _adb_reset_dir(cache_dir, log_path=logs_dir / "cache_reset.log")
        for run_index in range(1, request_count + 1):
            result = _run_gemma270_cpu(
                log_path=logs_dir / f"request_{run_index:02d}.log",
                prompt=prompt,
                max_num_tokens=max_num_tokens,
                max_output_tokens=max_output_tokens,
                cache_dir=cache_dir,
                num_cpu_threads=num_cpu_threads,
            )
            rows.append(_normalize_run_row(run_index=run_index, mode=mode, result=result))
    elif mode == "preloaded_warm":
        _adb_reset_dir(cache_dir, log_path=logs_dir / "cache_reset.log")
        preload_result = _run_gemma270_cpu(
            log_path=logs_dir / "preload.log",
            prompt=prompt,
            max_num_tokens=max_num_tokens,
            max_output_tokens=max_output_tokens,
            cache_dir=cache_dir,
            num_cpu_threads=num_cpu_threads,
        )
        preload_row = _normalize_run_row(run_index=0, mode=mode, result=preload_result)
        for run_index in range(1, request_count + 1):
            result = _run_gemma270_cpu(
                log_path=logs_dir / f"request_{run_index:02d}.log",
                prompt=prompt,
                max_num_tokens=max_num_tokens,
                max_output_tokens=max_output_tokens,
                cache_dir=cache_dir,
                num_cpu_threads=num_cpu_threads,
            )
            rows.append(_normalize_run_row(run_index=run_index, mode=mode, result=result))
    else:
        raise ValueError(f"Unsupported mode: {mode}")

    measured_total_latency_ms = sum(float(row["latency_ms"]) for row in rows)
    preload_latency_ms = float(preload_row["latency_ms"]) if preload_row is not None else 0.0
    return {
        "mode": mode,
        "status": "pass" if all(str(row["status"]) == "pass" for row in rows) else "fail",
        "request_count": request_count,
        "num_cpu_threads": num_cpu_threads,
        "max_num_tokens": max_num_tokens,
        "max_output_tokens": max_output_tokens,
        "preload": preload_row,
        "preload_latency_ms": preload_latency_ms,
        "measured_total_latency_ms": measured_total_latency_ms,
        "total_with_preload_latency_ms": measured_total_latency_ms + preload_latency_ms,
        "mean_request_latency_ms": measured_total_latency_ms / len(rows),
        "runs": rows,
    }


def build_service_summary(modes: list[dict[str, object]]) -> dict[str, object]:
    if not modes:
        raise ValueError("No modes were measured")
    rows_by_mode = {str(row["mode"]): row for row in modes}
    nocache = rows_by_mode["nocache"]
    cold_then_warm = rows_by_mode["cold_then_warm"]
    preloaded_warm = rows_by_mode["preloaded_warm"]
    nocache_total = float(nocache["measured_total_latency_ms"])
    cold_then_warm_total = float(cold_then_warm["measured_total_latency_ms"])
    preloaded_measured_total = float(preloaded_warm["measured_total_latency_ms"])
    preloaded_total = float(preloaded_warm["total_with_preload_latency_ms"])
    return {
        "status": "pass" if all(str(row["status"]) == "pass" for row in modes) else "fail",
        "request_count": int(nocache["request_count"]),
        "num_cpu_threads": nocache.get("num_cpu_threads"),
        "max_num_tokens": int(nocache["max_num_tokens"]),
        "max_output_tokens": int(nocache["max_output_tokens"]),
        "nocache_total_latency_ms": nocache_total,
        "cold_then_warm_total_latency_ms": cold_then_warm_total,
        "preloaded_warm_measured_total_latency_ms": preloaded_measured_total,
        "preloaded_warm_total_with_preload_latency_ms": preloaded_total,
        "cold_then_warm_speedup_vs_nocache": nocache_total / cold_then_warm_total,
        "preloaded_warm_speedup_vs_nocache_measured_only": nocache_total / preloaded_measured_total,
        "preloaded_warm_speedup_vs_nocache_including_preload": nocache_total / preloaded_total,
    }


def write_report(*, output_dir: Path, summary: dict[str, object], modes: list[dict[str, object]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {"summary": summary, "modes": modes}
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Gemma270 CPU Cache-Resident Service",
        "",
        f"- request count: `{summary['request_count']}`",
        f"- num cpu threads: `{summary['num_cpu_threads']}`",
        f"- max num tokens: `{summary['max_num_tokens']}`",
        f"- max output tokens: `{summary['max_output_tokens']}`",
        f"- nocache total latency ms: `{summary['nocache_total_latency_ms']}`",
        f"- cold-then-warm total latency ms: `{summary['cold_then_warm_total_latency_ms']}`",
        f"- preloaded-warm measured total latency ms: `{summary['preloaded_warm_measured_total_latency_ms']}`",
        f"- preloaded-warm total including preload ms: `{summary['preloaded_warm_total_with_preload_latency_ms']}`",
        f"- cold-then-warm speedup vs nocache: `{summary['cold_then_warm_speedup_vs_nocache']:.6f}`",
        (
            "- preloaded-warm speedup vs nocache "
            f"(measured only): `{summary['preloaded_warm_speedup_vs_nocache_measured_only']:.6f}`"
        ),
        (
            "- preloaded-warm speedup vs nocache "
            f"(including preload): `{summary['preloaded_warm_speedup_vs_nocache_including_preload']:.6f}`"
        ),
        "",
    ]
    for mode in modes:
        lines.extend(
            [
                f"## {mode['mode']}",
                "",
                f"- measured total latency ms: `{mode['measured_total_latency_ms']}`",
                f"- preload latency ms: `{mode['preload_latency_ms']}`",
                f"- total with preload latency ms: `{mode['total_with_preload_latency_ms']}`",
                f"- mean request latency ms: `{mode['mean_request_latency_ms']}`",
                "",
                "| run_index | latency_ms | response_text | log_path |",
                "| --- | --- | --- | --- |",
            ]
        )
        if mode["preload"] is not None:
            preload = mode["preload"]
            lines.append(
                f"| preload | {preload['latency_ms']} | {preload['response_text']} | {preload['log_path']} |"
            )
        for row in mode["runs"]:
            lines.append(
                f"| {row['run_index']} | {row['latency_ms']} | {row['response_text']} | {row['log_path']} |"
            )
        lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--request-count", type=int, default=DEFAULT_REQUEST_COUNT)
    parser.add_argument("--num-cpu-threads", type=int, default=None)
    parser.add_argument("--max-num-tokens", type=int, default=DEFAULT_MAX_NUM_TOKENS)
    parser.add_argument("--max-output-tokens", type=int, default=DEFAULT_MAX_OUTPUT_TOKENS)
    args = parser.parse_args(argv)

    if args.request_count <= 0:
        raise ValueError(f"request-count must be positive, got {args.request_count}")
    if args.max_num_tokens <= 0:
        raise ValueError(f"max-num-tokens must be positive, got {args.max_num_tokens}")
    if args.max_output_tokens <= 0:
        raise ValueError(f"max-output-tokens must be positive, got {args.max_output_tokens}")

    output_dir = Path(args.output_dir)
    modes = [
        _run_mode(
            mode=mode,
            output_dir=output_dir,
            request_count=args.request_count,
            cache_dir=args.cache_dir,
            prompt=args.prompt,
            num_cpu_threads=args.num_cpu_threads,
            max_num_tokens=args.max_num_tokens,
            max_output_tokens=args.max_output_tokens,
        )
        for mode in ("nocache", "cold_then_warm", "preloaded_warm")
    ]
    summary = build_service_summary(modes)
    write_report(output_dir=output_dir, summary=summary, modes=modes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
