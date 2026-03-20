"""Measured live-device CPU thread sweep utilities."""

from __future__ import annotations

from html import escape
import json
from pathlib import Path

from executor.device_workloads import _run_gemma270_cpu


DEFAULT_THREAD_COUNTS = (1, 2, 4, 8)
DEFAULT_PROMPT = "Reply exactly with OK."


def run_cpu_thread_sweep(
    *,
    output_dir: Path,
    thread_counts: tuple[int, ...] = DEFAULT_THREAD_COUNTS,
    prompt: str = DEFAULT_PROMPT,
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for thread_count in thread_counts:
        log_path = logs_dir / f"gemma270_cpu_threads_{thread_count}.log"
        result = _run_gemma270_cpu(
            log_path=log_path,
            prompt=prompt,
            num_cpu_threads=thread_count,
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


def build_summary(
    rows: list[dict[str, object]],
    *,
    baseline_thread_count: int,
) -> dict[str, object]:
    if not rows:
        raise ValueError("CPU thread sweep produced no rows")
    baseline_row = next(
        (row for row in rows if int(row["thread_count"]) == baseline_thread_count),
        None,
    )
    if baseline_row is None:
        raise ValueError(
            f"Baseline thread count {baseline_thread_count} was not present in CPU thread sweep"
        )
    best_row = min(
        rows,
        key=lambda row: (
            0 if row["status"] == "pass" else 1,
            float(row["latency_ms"]) if row["latency_ms"] is not None else float("inf"),
        ),
    )
    pass_count = sum(1 for row in rows if row["status"] == "pass")
    fail_count = len(rows) - pass_count
    baseline_latency = float(baseline_row["latency_ms"])
    best_latency = float(best_row["latency_ms"])
    return {
        "status": "pass" if fail_count == 0 else "fail",
        "stage_id": str(rows[0]["stage_id"]),
        "baseline_thread_count": baseline_thread_count,
        "baseline_latency_ms": baseline_latency,
        "best_thread_count": int(best_row["thread_count"]),
        "best_latency_ms": best_latency,
        "best_speedup_vs_baseline": baseline_latency / best_latency,
        "pass_count": pass_count,
        "fail_count": fail_count,
    }


def write_report(
    output_dir: Path,
    summary: dict[str, object],
    rows: list[dict[str, object]],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {"summary": summary, "rows": rows}
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_dir / "report.md").write_text(
        _render_markdown(summary, rows),
        encoding="utf-8",
    )
    (output_dir / "report.html").write_text(
        _render_html(summary, rows),
        encoding="utf-8",
    )


def _render_markdown(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    lines = [
        "# Gemma270 CPU Thread Sweep",
        "",
        f"- status: `{summary['status']}`",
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
            f"| {row['thread_count']} | {row['status']} | {row['latency_ms']} | "
            f"{row['response_text']} | {row['log_path']} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    speedup_text = f"{float(summary['best_speedup_vs_baseline']):.6f}"
    header = [
        "<html><body>",
        "<h1>Gemma270 CPU Thread Sweep</h1>",
        "<ul>",
        f"<li>status: <code>{escape(str(summary['status']))}</code></li>",
        f"<li>baseline_thread_count: <code>{escape(str(summary['baseline_thread_count']))}</code></li>",
        f"<li>best_thread_count: <code>{escape(str(summary['best_thread_count']))}</code></li>",
        f"<li>best_latency_ms: <code>{escape(str(summary['best_latency_ms']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{escape(speedup_text)}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>thread_count</th><th>status</th><th>latency_ms</th><th>response_text</th><th>log_path</th></tr>",
    ]
    body = [
        (
            "<tr>"
            f"<td>{escape(str(row['thread_count']))}</td>"
            f"<td>{escape(str(row['status']))}</td>"
            f"<td>{escape(str(row['latency_ms']))}</td>"
            f"<td>{escape(str(row['response_text']))}</td>"
            f"<td>{escape(str(row['log_path']))}</td>"
            "</tr>"
        )
        for row in rows
    ]
    footer = ["</table>", "</body></html>"]
    return "\n".join(header + body + footer) + "\n"
