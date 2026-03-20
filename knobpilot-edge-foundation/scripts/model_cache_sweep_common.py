#!/usr/bin/env python3
"""Shared helpers for live-device model cache sweeps."""

from __future__ import annotations

from html import escape
import json
from pathlib import Path


def require_cache_marker(
    *,
    result_metadata: dict[str, object],
    cache_state: str,
    require_build: bool,
    require_load: bool,
    log_path: Path,
) -> None:
    cache = result_metadata.get("cache", {})
    if not isinstance(cache, dict):
        cache = {}
    if require_build and not bool(cache.get("cache_build_detected", False)):
        raise RuntimeError(
            f"Cache state {cache_state!r} expected cache build markers but none were observed. "
            f"See log: {log_path}"
        )
    if require_load and not bool(cache.get("cache_load_detected", False)):
        raise RuntimeError(
            f"Cache state {cache_state!r} expected cache load markers but none were observed. "
            f"See log: {log_path}"
        )


def normalize_cache_row(
    *,
    cache_state: str,
    result,
) -> dict[str, object]:
    metadata = dict(result.metadata)
    return {
        "cache_state": cache_state,
        "status": result.status,
        "latency_ms": result.latency_ms,
        "response_text": result.response_text,
        "log_path": result.log_path,
        "metadata": metadata,
        "energy_mj": metadata.get("energy_mj"),
        "mean_power_mw": metadata.get("mean_power_mw"),
        "energy_available": metadata.get("energy_available", False),
    }


def build_cache_sweep_summary(
    rows: list[dict[str, object]],
    *,
    baseline_cache_state: str,
    sweep_name: str,
) -> dict[str, object]:
    if not rows:
        raise ValueError(f"{sweep_name} produced no rows")
    baseline_row = next(
        (row for row in rows if str(row["cache_state"]) == baseline_cache_state),
        None,
    )
    if baseline_row is None:
        raise ValueError(
            f"Baseline cache state {baseline_cache_state!r} not present in {sweep_name}"
        )
    cold_row = next((row for row in rows if str(row["cache_state"]) == "cold_cache"), None)
    warm_row = next((row for row in rows if str(row["cache_state"]) == "warm_cache"), None)
    if cold_row is None or warm_row is None:
        raise ValueError(f"{sweep_name} requires both cold_cache and warm_cache rows")
    best_row = min(rows, key=lambda row: float(row["latency_ms"]))
    baseline_latency = float(baseline_row["latency_ms"])
    best_latency = float(best_row["latency_ms"])
    cold_latency = float(cold_row["latency_ms"])
    warm_latency = float(warm_row["latency_ms"])
    return {
        "status": "pass" if all(row["status"] == "pass" for row in rows) else "fail",
        "baseline_cache_state": baseline_cache_state,
        "baseline_latency_ms": baseline_latency,
        "best_cache_state": str(best_row["cache_state"]),
        "best_latency_ms": best_latency,
        "best_speedup_vs_baseline": baseline_latency / best_latency,
        "warm_vs_cold_speedup": cold_latency / warm_latency,
        "row_count": len(rows),
    }


def write_cache_sweep_report(
    *,
    output_dir: Path,
    summary: dict[str, object],
    rows: list[dict[str, object]],
    title: str,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {"summary": summary, "rows": rows}
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_dir / "report.md").write_text(
        _render_markdown(summary=summary, rows=rows, title=title),
        encoding="utf-8",
    )
    (output_dir / "report.html").write_text(
        _render_html(summary=summary, rows=rows, title=title),
        encoding="utf-8",
    )


def _render_markdown(
    *,
    summary: dict[str, object],
    rows: list[dict[str, object]],
    title: str,
) -> str:
    lines = [
        f"# {title}",
        "",
        f"- baseline cache state: `{summary['baseline_cache_state']}`",
        f"- best cache state: `{summary['best_cache_state']}`",
        f"- best latency ms: `{summary['best_latency_ms']}`",
        f"- best speedup vs baseline: `{summary['best_speedup_vs_baseline']:.6f}`",
        f"- warm vs cold speedup: `{summary['warm_vs_cold_speedup']:.6f}`",
        "",
        "| cache_state | status | latency_ms | energy_mj | mean_power_mw | response_text | log_path |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['cache_state']} | {row['status']} | {row['latency_ms']} | "
            f"{row.get('energy_mj', 'N/A')} | {row.get('mean_power_mw', 'N/A')} | "
            f"{row.get('response_text', '')} | {row['log_path']} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(
    *,
    summary: dict[str, object],
    rows: list[dict[str, object]],
    title: str,
) -> str:
    parts = [
        "<html><body>",
        f"<h1>{escape(title)}</h1>",
        "<ul>",
        f"<li>baseline_cache_state: <code>{escape(str(summary['baseline_cache_state']))}</code></li>",
        f"<li>best_cache_state: <code>{escape(str(summary['best_cache_state']))}</code></li>",
        f"<li>best_latency_ms: <code>{escape(str(summary['best_latency_ms']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{float(summary['best_speedup_vs_baseline']):.6f}</code></li>",
        f"<li>warm_vs_cold_speedup: <code>{float(summary['warm_vs_cold_speedup']):.6f}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>cache_state</th><th>status</th><th>latency_ms</th><th>energy_mj</th><th>mean_power_mw</th><th>response_text</th><th>log_path</th></tr>",
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{escape(str(row['cache_state']))}</td>"
            f"<td>{escape(str(row['status']))}</td>"
            f"<td>{escape(str(row['latency_ms']))}</td>"
            f"<td>{escape(str(row.get('energy_mj', 'N/A')))}</td>"
            f"<td>{escape(str(row.get('mean_power_mw', 'N/A')))}</td>"
            f"<td>{escape(str(row.get('response_text', '')))}</td>"
            f"<td>{escape(str(row['log_path']))}</td>"
            "</tr>"
        )
    parts.extend(["</table>", "</body></html>"])
    return "\n".join(parts) + "\n"
