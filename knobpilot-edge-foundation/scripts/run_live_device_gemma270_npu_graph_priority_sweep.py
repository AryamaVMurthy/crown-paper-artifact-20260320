#!/usr/bin/env python3
"""Run a bounded Gemma270 NPU graph-priority sweep on device."""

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


DEFAULT_GRAPH_PRIORITIES = ("default", "low", "normal", "normal_high", "high")
GRAPH_PRIORITY_ENV_NAME = "LITERT_LM_QNN_GRAPH_PRIORITY"


def run_graph_priority_sweep(
    *,
    output_dir: Path,
    graph_priorities: tuple[str, ...] = DEFAULT_GRAPH_PRIORITIES,
    prompt: str = "Reply exactly with OK.",
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for graph_priority in graph_priorities:
        log_path = logs_dir / f"gemma270_npu_graph_priority_{graph_priority}.log"
        result = _run_gemma270_npu(
            log_path=log_path,
            prompt=prompt,
            expected_output="OK",
            env_exports={GRAPH_PRIORITY_ENV_NAME: graph_priority},
        )
        rows.append(
            {
                "graph_priority": graph_priority,
                "status": result.status,
                "latency_ms": result.latency_ms,
                "response_text": result.response_text,
                "log_path": result.log_path,
                "metadata": result.metadata,
            }
        )
    return rows


def build_summary(
    rows: list[dict[str, object]], *, baseline_graph_priority: str
) -> dict[str, object]:
    if not rows:
        raise ValueError("Graph priority sweep produced no rows")
    baseline_row = next(
        (
            row
            for row in rows
            if str(row["graph_priority"]) == baseline_graph_priority
        ),
        None,
    )
    if baseline_row is None:
        raise ValueError(
            "Baseline graph_priority "
            f"{baseline_graph_priority!r} not present in graph priority sweep"
        )
    best_row = min(rows, key=lambda row: float(row["latency_ms"]))
    baseline_latency = float(baseline_row["latency_ms"])
    best_latency = float(best_row["latency_ms"])
    return {
        "status": "pass" if all(row["status"] == "pass" for row in rows) else "fail",
        "baseline_graph_priority": baseline_graph_priority,
        "baseline_latency_ms": baseline_latency,
        "best_graph_priority": str(best_row["graph_priority"]),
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
        "# Gemma270 NPU Graph Priority Sweep",
        "",
        f"- baseline graph_priority: `{summary['baseline_graph_priority']}`",
        f"- best graph_priority: `{summary['best_graph_priority']}`",
        f"- best latency ms: `{summary['best_latency_ms']}`",
        f"- best speedup vs baseline: `{summary['best_speedup_vs_baseline']:.6f}`",
        "",
        "| graph_priority | status | latency_ms | response_text | log_path |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['graph_priority']} | {row['status']} | {row['latency_ms']} | {row['response_text']} | {row['log_path']} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    speedup_text = f"{float(summary['best_speedup_vs_baseline']):.6f}"
    parts = [
        "<html><body>",
        "<h1>Gemma270 NPU Graph Priority Sweep</h1>",
        "<ul>",
        f"<li>baseline_graph_priority: <code>{escape(str(summary['baseline_graph_priority']))}</code></li>",
        f"<li>best_graph_priority: <code>{escape(str(summary['best_graph_priority']))}</code></li>",
        f"<li>best_latency_ms: <code>{escape(str(summary['best_latency_ms']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{escape(speedup_text)}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>graph_priority</th><th>status</th><th>latency_ms</th><th>response_text</th><th>log_path</th></tr>",
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{escape(str(row['graph_priority']))}</td>"
            f"<td>{escape(str(row['status']))}</td>"
            f"<td>{escape(str(row['latency_ms']))}</td>"
            f"<td>{escape(str(row['response_text']))}</td>"
            f"<td>{escape(str(row['log_path']))}</td>"
            "</tr>"
        )
    parts.extend(["</table>", "</body></html>"])
    return "\n".join(parts) + "\n"


def _parse_graph_priorities(raw_value: str) -> tuple[str, ...]:
    values = tuple(item.strip() for item in raw_value.split(",") if item.strip())
    if not values:
        raise ValueError("At least one graph_priority value must be provided")
    return values


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument(
        "--graph-priorities",
        default="default,low,normal,normal_high,high",
    )
    parser.add_argument("--baseline-graph-priority", default="default")
    parser.add_argument("--prompt", default="Reply exactly with OK.")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    rows = run_graph_priority_sweep(
        output_dir=output_dir,
        graph_priorities=_parse_graph_priorities(args.graph_priorities),
        prompt=args.prompt,
    )
    summary = build_summary(rows, baseline_graph_priority=args.baseline_graph_priority)
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
