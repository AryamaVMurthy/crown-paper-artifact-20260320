#!/usr/bin/env python3
"""Run a bounded Gemma270 NPU HTP performance mode sweep on device."""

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


DEFAULT_MODES = ("burst", "balanced", "sustained_high_performance")
HTP_ENV_NAME = "LITERT_LM_QNN_HTP_PERFORMANCE_MODE"


def run_htp_mode_sweep(
    *,
    output_dir: Path,
    modes: tuple[str, ...] = DEFAULT_MODES,
    prompt: str = "Reply exactly with OK.",
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for mode in modes:
        log_path = logs_dir / f"gemma270_npu_htp_{mode}.log"
        result = _run_gemma270_npu(
            log_path=log_path,
            prompt=prompt,
            expected_output="OK",
            env_exports={HTP_ENV_NAME: mode},
        )
        rows.append(
            {
                "mode": mode,
                "status": result.status,
                "latency_ms": result.latency_ms,
                "response_text": result.response_text,
                "log_path": result.log_path,
                "metadata": result.metadata,
            }
        )
    return rows


def build_summary(rows: list[dict[str, object]], *, baseline_mode: str) -> dict[str, object]:
    if not rows:
        raise ValueError("HTP mode sweep produced no rows")
    baseline_row = next((row for row in rows if row["mode"] == baseline_mode), None)
    if baseline_row is None:
        raise ValueError(f"Baseline mode {baseline_mode!r} not present in HTP sweep")
    best_row = min(rows, key=lambda row: float(row["latency_ms"]))
    baseline_latency = float(baseline_row["latency_ms"])
    best_latency = float(best_row["latency_ms"])
    return {
        "status": "pass" if all(row["status"] == "pass" for row in rows) else "fail",
        "baseline_mode": baseline_mode,
        "baseline_latency_ms": baseline_latency,
        "best_mode": str(best_row["mode"]),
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
        "# Gemma270 NPU HTP Sweep",
        "",
        f"- baseline mode: `{summary['baseline_mode']}`",
        f"- best mode: `{summary['best_mode']}`",
        f"- best latency ms: `{summary['best_latency_ms']}`",
        f"- best speedup vs baseline: `{summary['best_speedup_vs_baseline']:.6f}`",
        "",
        "| mode | status | latency_ms | response_text | log_path |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['mode']} | {row['status']} | {row['latency_ms']} | {row['response_text']} | {row['log_path']} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    speedup_text = f"{float(summary['best_speedup_vs_baseline']):.6f}"
    parts = [
        "<html><body>",
        "<h1>Gemma270 NPU HTP Sweep</h1>",
        "<ul>",
        f"<li>baseline_mode: <code>{escape(str(summary['baseline_mode']))}</code></li>",
        f"<li>best_mode: <code>{escape(str(summary['best_mode']))}</code></li>",
        f"<li>best_latency_ms: <code>{escape(str(summary['best_latency_ms']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{escape(speedup_text)}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>mode</th><th>status</th><th>latency_ms</th><th>response_text</th><th>log_path</th></tr>",
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{escape(str(row['mode']))}</td>"
            f"<td>{escape(str(row['status']))}</td>"
            f"<td>{escape(str(row['latency_ms']))}</td>"
            f"<td>{escape(str(row['response_text']))}</td>"
            f"<td>{escape(str(row['log_path']))}</td>"
            "</tr>"
        )
    parts.extend(["</table>", "</body></html>"])
    return "\n".join(parts) + "\n"


def _parse_modes(raw_value: str) -> tuple[str, ...]:
    modes = tuple(item.strip() for item in raw_value.split(",") if item.strip())
    if not modes:
        raise ValueError("At least one HTP mode must be provided")
    return modes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--modes", default="burst,balanced,sustained_high_performance")
    parser.add_argument("--baseline-mode", default="burst")
    parser.add_argument("--prompt", default="Reply exactly with OK.")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    rows = run_htp_mode_sweep(output_dir=output_dir, modes=_parse_modes(args.modes), prompt=args.prompt)
    summary = build_summary(rows, baseline_mode=args.baseline_mode)
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
