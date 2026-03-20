#!/usr/bin/env python3
"""Run a bounded Gemma270 NPU cache-state sweep on device."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import _adb_reset_dir, _run_gemma270_npu
from scripts.model_cache_sweep_common import (
    build_cache_sweep_summary,
    normalize_cache_row,
    require_cache_marker,
    write_cache_sweep_report,
)


DEFAULT_CACHE_STATES = ("nocache", "cold_cache", "warm_cache")
DEFAULT_CACHE_DIR = "/data/local/tmp/litert_matrix_20260314/cache/gemma270_npu"


def run_npu_cache_sweep(
    *,
    output_dir: Path,
    cache_states: tuple[str, ...] = DEFAULT_CACHE_STATES,
    cache_dir: str = DEFAULT_CACHE_DIR,
    prompt: str = "Reply exactly with OK.",
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for cache_state in cache_states:
        log_path = logs_dir / f"gemma270_npu_{cache_state}.log"
        if cache_state == "nocache":
            result = _run_gemma270_npu(
                log_path=log_path,
                prompt=prompt,
                disable_cache=True,
            )
        elif cache_state == "cold_cache":
            _adb_reset_dir(
                cache_dir,
                log_path=logs_dir / "gemma270_npu_cold_cache_reset.log",
            )
            result = _run_gemma270_npu(
                log_path=log_path,
                prompt=prompt,
                cache_dir=cache_dir,
            )
            require_cache_marker(
                result_metadata=result.metadata,
                cache_state=cache_state,
                require_build=True,
                require_load=False,
                log_path=log_path,
            )
        elif cache_state == "warm_cache":
            result = _run_gemma270_npu(
                log_path=log_path,
                prompt=prompt,
                cache_dir=cache_dir,
            )
            require_cache_marker(
                result_metadata=result.metadata,
                cache_state=cache_state,
                require_build=False,
                require_load=True,
                log_path=log_path,
            )
        else:
            raise ValueError(f"Unsupported cache_state: {cache_state}")
        rows.append(normalize_cache_row(cache_state=cache_state, result=result))
    return rows


def build_summary(
    rows: list[dict[str, object]], *, baseline_cache_state: str
) -> dict[str, object]:
    return build_cache_sweep_summary(
        rows,
        baseline_cache_state=baseline_cache_state,
        sweep_name="NPU cache sweep",
    )


def write_report(output_dir: Path, summary: dict[str, object], rows: list[dict[str, object]]) -> None:
    write_cache_sweep_report(
        output_dir=output_dir,
        summary=summary,
        rows=rows,
        title="Gemma270 NPU Cache Sweep",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR)
    parser.add_argument("--baseline-cache-state", default="nocache")
    parser.add_argument("--prompt", default="Reply exactly with OK.")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    rows = run_npu_cache_sweep(
        output_dir=output_dir,
        cache_dir=args.cache_dir,
        prompt=args.prompt,
    )
    summary = build_summary(rows, baseline_cache_state=args.baseline_cache_state)
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
