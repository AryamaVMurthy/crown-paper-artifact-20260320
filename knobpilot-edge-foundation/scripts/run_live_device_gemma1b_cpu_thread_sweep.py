#!/usr/bin/env python3
"""Run the measured Gemma1B CPU thread sweep on the connected SM8750 device."""

from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import _run_gemma1b_cpu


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


def run_cpu_thread_sweep(
    *,
    output_dir: Path,
    thread_counts: tuple[int, ...],
    prompt: str = "Reply exactly with OK.",
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for thread_count in thread_counts:
        log_path = logs_dir / f"gemma1b_cpu_threads_{thread_count}.log"
        result = _run_gemma1b_cpu(
            log_path=log_path,
            prompt=prompt,
            num_cpu_threads=thread_count,
            expected_output="OK",
        )
        rows.append(
            {
                "stage_id": result.stage_id,
                "thread_count": thread_count,
                "status": result.status,
                "latency_ms": result.latency_ms,
                "response_text": result.response_text,
                "log_path": result.log_path,
                "metadata": result.metadata,
            }
        )
    return rows


def build_summary(rows: list[dict[str, object]], *, baseline_thread_count: int) -> dict[str, object]:
    if not rows:
        raise ValueError("CPU thread sweep produced no rows")
    baseline_row = next(
        (row for row in rows if int(row["thread_count"]) == baseline_thread_count),
        None,
    )
    if baseline_row is None:
        raise ValueError(
            f"Baseline thread count {baseline_thread_count!r} was not present in CPU thread sweep"
        )
    best_row = min(rows, key=lambda row: float(row["latency_ms"]))
    baseline_latency = float(baseline_row["latency_ms"])
    best_latency = float(best_row["latency_ms"])
    return {
        "status": "pass" if all(row["status"] == "pass" for row in rows) else "fail",
        "stage_id": str(rows[0]["stage_id"]),
        "baseline_thread_count": baseline_thread_count,
        "baseline_latency_ms": baseline_latency,
        "best_thread_count": int(best_row["thread_count"]),
        "best_latency_ms": best_latency,
        "best_speedup_vs_baseline": baseline_latency / best_latency,
        "row_count": len(rows),
    }


def write_report(output_dir: Path, summary: dict[str, object], rows: list[dict[str, object]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {"summary": summary, "rows": rows}
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    (output_dir / "report.md").write_text(_render_markdown(summary, rows), encoding="utf-8")
    (output_dir / "report.html").write_text(_render_html(summary, rows), encoding="utf-8")


def _render_markdown(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    lines = [
        "# Gemma1B CPU Thread Sweep",
        "",
        f"- baseline thread count: `{summary['baseline_thread_count']}`",
        f"- best thread count: `{summary['best_thread_count']}`",
        f"- best latency ms: `{summary['best_latency_ms']}`",
        f"- best speedup vs baseline: `{summary['best_speedup_vs_baseline']:.6f}`",
        "",
        "| thread_count | status | latency_ms | response_text | log_path |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['thread_count']} | {row['status']} | {row['latency_ms']} | {row['response_text']} | {row['log_path']} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    speedup_text = f"{float(summary['best_speedup_vs_baseline']):.6f}"
    parts = [
        "<html><body>",
        "<h1>Gemma1B CPU Thread Sweep</h1>",
        "<ul>",
        f"<li>baseline_thread_count: <code>{escape(str(summary['baseline_thread_count']))}</code></li>",
        f"<li>best_thread_count: <code>{escape(str(summary['best_thread_count']))}</code></li>",
        f"<li>best_latency_ms: <code>{escape(str(summary['best_latency_ms']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{escape(speedup_text)}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>thread_count</th><th>status</th><th>latency_ms</th><th>response_text</th><th>log_path</th></tr>",
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{escape(str(row['thread_count']))}</td>"
            f"<td>{escape(str(row['status']))}</td>"
            f"<td>{escape(str(row['latency_ms']))}</td>"
            f"<td>{escape(str(row['response_text']))}</td>"
            f"<td>{escape(str(row['log_path']))}</td>"
            "</tr>"
        )
    parts.extend(["</table>", "</body></html>"])
    return "\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--thread-counts", default="1,2,4,8")
    parser.add_argument("--baseline-thread-count", type=int, default=1)
    parser.add_argument("--prompt", default="Reply exactly with OK.")
    args = parser.parse_args(argv)

    thread_counts = _parse_thread_counts(args.thread_counts)
    output_dir = Path(args.output_dir)
    rows = run_cpu_thread_sweep(output_dir=output_dir, thread_counts=thread_counts, prompt=args.prompt)
    summary = build_summary(rows, baseline_thread_count=args.baseline_thread_count)
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
