#!/usr/bin/env python3
"""Run a bounded Gemma270 NPU HVX-thread sweep on device."""

from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import _run_gemma270_npu


DEFAULT_NUM_HVX_THREADS = (0, 1, 2, 4)
NUM_HVX_THREADS_ENV_NAME = "LITERT_LM_QNN_NUM_HVX_THREADS"


def run_hvx_thread_sweep(
    *,
    output_dir: Path,
    num_hvx_threads: tuple[int, ...] = DEFAULT_NUM_HVX_THREADS,
    prompt: str = "Reply exactly with OK.",
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for hvx_threads in num_hvx_threads:
        log_path = logs_dir / f"gemma270_npu_hvx_{hvx_threads}.log"
        result = _run_gemma270_npu(
            log_path=log_path,
            prompt=prompt,
            expected_output="OK",
            env_exports={NUM_HVX_THREADS_ENV_NAME: str(hvx_threads)},
        )
        rows.append(
            {
                "num_hvx_threads": hvx_threads,
                "status": result.status,
                "latency_ms": result.latency_ms,
                "response_text": result.response_text,
                "log_path": result.log_path,
                "metadata": result.metadata,
            }
        )
    return rows


def build_summary(
    rows: list[dict[str, object]], *, baseline_num_hvx_threads: int
) -> dict[str, object]:
    if not rows:
        raise ValueError("HVX sweep produced no rows")
    baseline_row = next(
        (
            row
            for row in rows
            if int(row["num_hvx_threads"]) == baseline_num_hvx_threads
        ),
        None,
    )
    if baseline_row is None:
        raise ValueError(
            "Baseline HVX setting "
            f"{baseline_num_hvx_threads!r} not present in HVX sweep"
        )
    best_row = min(rows, key=lambda row: float(row["latency_ms"]))
    baseline_latency = float(baseline_row["latency_ms"])
    best_latency = float(best_row["latency_ms"])
    return {
        "status": "pass" if all(row["status"] == "pass" for row in rows) else "fail",
        "baseline_num_hvx_threads": baseline_num_hvx_threads,
        "baseline_latency_ms": baseline_latency,
        "best_num_hvx_threads": int(best_row["num_hvx_threads"]),
        "best_latency_ms": best_latency,
        "best_speedup_vs_baseline": baseline_latency / best_latency,
        "row_count": len(rows),
    }


def write_report(
    output_dir: Path, summary: dict[str, object], rows: list[dict[str, object]]
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {"summary": summary, "rows": rows}
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8"
    )
    (output_dir / "report.md").write_text(
        _render_markdown(summary, rows), encoding="utf-8"
    )
    (output_dir / "report.html").write_text(
        _render_html(summary, rows), encoding="utf-8"
    )


def _render_markdown(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    lines = [
        "# Gemma270 NPU HVX Sweep",
        "",
        f"- baseline num_hvx_threads: `{summary['baseline_num_hvx_threads']}`",
        f"- best num_hvx_threads: `{summary['best_num_hvx_threads']}`",
        f"- best latency ms: `{summary['best_latency_ms']}`",
        f"- best speedup vs baseline: `{summary['best_speedup_vs_baseline']:.6f}`",
        "",
        "| num_hvx_threads | status | latency_ms | response_text | log_path |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['num_hvx_threads']} | {row['status']} | {row['latency_ms']} | {row['response_text']} | {row['log_path']} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    speedup_text = f"{float(summary['best_speedup_vs_baseline']):.6f}"
    parts = [
        "<html><body>",
        "<h1>Gemma270 NPU HVX Sweep</h1>",
        "<ul>",
        f"<li>baseline_num_hvx_threads: <code>{escape(str(summary['baseline_num_hvx_threads']))}</code></li>",
        f"<li>best_num_hvx_threads: <code>{escape(str(summary['best_num_hvx_threads']))}</code></li>",
        f"<li>best_latency_ms: <code>{escape(str(summary['best_latency_ms']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{escape(speedup_text)}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>num_hvx_threads</th><th>status</th><th>latency_ms</th><th>response_text</th><th>log_path</th></tr>",
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{escape(str(row['num_hvx_threads']))}</td>"
            f"<td>{escape(str(row['status']))}</td>"
            f"<td>{escape(str(row['latency_ms']))}</td>"
            f"<td>{escape(str(row['response_text']))}</td>"
            f"<td>{escape(str(row['log_path']))}</td>"
            "</tr>"
        )
    parts.extend(["</table>", "</body></html>"])
    return "\n".join(parts) + "\n"


def _parse_num_hvx_threads(raw_value: str) -> tuple[int, ...]:
    values = []
    for item in raw_value.split(","):
        item = item.strip()
        if not item:
            continue
        value = int(item)
        if value < 0:
            raise ValueError(f"num_hvx_threads must be non-negative, got {value}")
        values.append(value)
    if not values:
        raise ValueError("At least one num_hvx_threads value must be provided")
    return tuple(values)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--num-hvx-threads", default="0,1,2,4")
    parser.add_argument("--baseline-num-hvx-threads", type=int, default=0)
    parser.add_argument("--prompt", default="Reply exactly with OK.")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    rows = run_hvx_thread_sweep(
        output_dir=output_dir,
        num_hvx_threads=_parse_num_hvx_threads(args.num_hvx_threads),
        prompt=args.prompt,
    )
    summary = build_summary(rows, baseline_num_hvx_threads=args.baseline_num_hvx_threads)
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
