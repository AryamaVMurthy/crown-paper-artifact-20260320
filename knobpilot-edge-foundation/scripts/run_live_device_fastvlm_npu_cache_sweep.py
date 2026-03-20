#!/usr/bin/env python3
"""Run a bounded FastVLM NPU cache-state sweep on device."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import _adb_reset_dir, _run_fastvlm_npu
from scripts.model_cache_sweep_common import (
    build_cache_sweep_summary,
    normalize_cache_row,
    require_cache_marker,
    write_cache_sweep_report,
)


DEFAULT_CACHE_STATES = ("nocache", "cold_cache", "warm_cache")
DEFAULT_CACHE_DIR = "/data/local/tmp/litert_matrix_20260314/cache/fastvlm_npu"
DEFAULT_IMAGE_PATH = REPO_ROOT / "IMAGES" / "person.jpeg"


def run_npu_cache_sweep(
    *,
    output_dir: Path,
    image_host_path: Path = DEFAULT_IMAGE_PATH,
    cache_states: tuple[str, ...] = DEFAULT_CACHE_STATES,
    cache_dir: str = DEFAULT_CACHE_DIR,
    prompt: str | None = None,
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for cache_state in cache_states:
        marker_error: str | None = None
        log_path = logs_dir / f"fastvlm_npu_{cache_state}.log"
        if cache_state == "nocache":
            result = _run_fastvlm_npu(
                log_path=log_path,
                image_host_path=image_host_path,
                prompt=prompt,
                disable_cache=True,
            )
        elif cache_state == "cold_cache":
            _adb_reset_dir(cache_dir, log_path=logs_dir / "fastvlm_npu_cold_cache_reset.log")
            result = _run_fastvlm_npu(
                log_path=log_path,
                image_host_path=image_host_path,
                prompt=prompt,
                cache_dir=cache_dir,
            )
            try:
                require_cache_marker(
                    result_metadata=result.metadata,
                    cache_state=cache_state,
                    require_build=True,
                    require_load=False,
                    log_path=log_path,
                )
            except RuntimeError as exc:
                marker_error = str(exc)
        elif cache_state == "warm_cache":
            result = _run_fastvlm_npu(
                log_path=log_path,
                image_host_path=image_host_path,
                prompt=prompt,
                cache_dir=cache_dir,
            )
            try:
                require_cache_marker(
                    result_metadata=result.metadata,
                    cache_state=cache_state,
                    require_build=False,
                    require_load=True,
                    log_path=log_path,
                )
            except RuntimeError as exc:
                marker_error = str(exc)
        else:
            raise ValueError(f"Unsupported cache_state: {cache_state}")
        row = normalize_cache_row(cache_state=cache_state, result=result)
        if marker_error is not None:
            row["status"] = "fail"
            row["failure_reason"] = marker_error
        rows.append(row)
    return rows


def build_summary(rows: list[dict[str, object]], *, baseline_cache_state: str) -> dict[str, object]:
    return build_cache_sweep_summary(
        rows,
        baseline_cache_state=baseline_cache_state,
        sweep_name="FastVLM NPU cache sweep",
    )


def write_report(output_dir: Path, summary: dict[str, object], rows: list[dict[str, object]]) -> None:
    write_cache_sweep_report(
        output_dir=output_dir,
        summary=summary,
        rows=rows,
        title="FastVLM NPU Cache Sweep",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--image-host-path", type=Path, default=DEFAULT_IMAGE_PATH)
    parser.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR)
    parser.add_argument("--baseline-cache-state", default="nocache")
    parser.add_argument("--prompt", default=None)
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    rows = run_npu_cache_sweep(
        output_dir=output_dir,
        image_host_path=args.image_host_path,
        cache_dir=args.cache_dir,
        prompt=args.prompt,
    )
    summary = build_summary(rows, baseline_cache_state=args.baseline_cache_state)
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
