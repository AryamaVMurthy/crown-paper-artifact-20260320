#!/usr/bin/env python3
"""Run the measured Gemma270 CPU thread sweep on the connected SM8750 device."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_device_cpu_thread_sweep import build_summary, run_cpu_thread_sweep, write_report


def _parse_thread_counts(raw_value: str) -> tuple[int, ...]:
    counts = []
    for item in raw_value.split(","):
        item = item.strip()
        if not item:
            continue
        count = int(item)
        if count <= 0:
            raise ValueError(f"Thread counts must be positive, got {count}")
        counts.append(count)
    if not counts:
        raise ValueError("At least one thread count must be provided")
    return tuple(counts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--thread-counts", default="1,2,4,8")
    parser.add_argument("--baseline-thread-count", type=int, default=1)
    parser.add_argument("--prompt", default="Reply exactly with OK.")
    args = parser.parse_args(argv)

    thread_counts = _parse_thread_counts(args.thread_counts)
    output_dir = Path(args.output_dir)
    rows = run_cpu_thread_sweep(
        output_dir=output_dir,
        thread_counts=thread_counts,
        prompt=args.prompt,
    )
    summary = build_summary(rows, baseline_thread_count=args.baseline_thread_count)
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
