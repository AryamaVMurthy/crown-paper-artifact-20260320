#!/usr/bin/env python3
"""Run a bounded Gemma270 NPU HTP+VTCM combo sweep on device."""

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


DEFAULT_MODES = (
    "default",
    "sustained_high_performance",
    "burst",
    "high_performance",
    "balanced",
)
DEFAULT_VTCM_SIZES_MB = (0, 2, 4, 8)
HTP_ENV_NAME = "LITERT_LM_QNN_HTP_PERFORMANCE_MODE"
VTCM_ENV_NAME = "LITERT_LM_QNN_VTCM_SIZE_MB"


def run_combo_sweep(
    *,
    output_dir: Path,
    modes: tuple[str, ...] = DEFAULT_MODES,
    vtcm_sizes_mb: tuple[int, ...] = DEFAULT_VTCM_SIZES_MB,
    prompt: str = "Reply exactly with OK.",
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    for mode in modes:
        for vtcm_size_mb in vtcm_sizes_mb:
            log_path = logs_dir / f"gemma270_npu_{mode}_{vtcm_size_mb}mb.log"
            result = _run_gemma270_npu(
                log_path=log_path,
                prompt=prompt,
                expected_output="OK",
                env_exports={
                    HTP_ENV_NAME: mode,
                    VTCM_ENV_NAME: str(vtcm_size_mb),
                },
            )
            rows.append(
                {
                    "mode": mode,
                    "vtcm_size_mb": vtcm_size_mb,
                    "status": result.status,
                    "latency_ms": result.latency_ms,
                    "response_text": result.response_text,
                    "log_path": result.log_path,
                    "metadata": result.metadata,
                }
            )
    return rows


def build_summary(
    rows: list[dict[str, object]], *, baseline_mode: str, baseline_vtcm_size_mb: int
) -> dict[str, object]:
    if not rows:
        raise ValueError("Combo sweep produced no rows")
    baseline_row = next(
        (
            row
            for row in rows
            if str(row["mode"]) == baseline_mode
            and int(row["vtcm_size_mb"]) == baseline_vtcm_size_mb
        ),
        None,
    )
    if baseline_row is None:
        raise ValueError(
            "Baseline combination "
            f"mode={baseline_mode!r}, vtcm_size_mb={baseline_vtcm_size_mb!r} "
            "not present in combo sweep"
        )
    best_row = min(rows, key=lambda row: float(row["latency_ms"]))
    baseline_latency = float(baseline_row["latency_ms"])
    best_latency = float(best_row["latency_ms"])
    return {
        "status": "pass" if all(row["status"] == "pass" for row in rows) else "fail",
        "baseline_mode": baseline_mode,
        "baseline_vtcm_size_mb": baseline_vtcm_size_mb,
        "baseline_latency_ms": baseline_latency,
        "best_mode": str(best_row["mode"]),
        "best_vtcm_size_mb": int(best_row["vtcm_size_mb"]),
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
        "# Gemma270 NPU HTP+VTCM Combo Sweep",
        "",
        f"- baseline mode: `{summary['baseline_mode']}`",
        f"- baseline VTCM size MB: `{summary['baseline_vtcm_size_mb']}`",
        f"- best mode: `{summary['best_mode']}`",
        f"- best VTCM size MB: `{summary['best_vtcm_size_mb']}`",
        f"- best latency ms: `{summary['best_latency_ms']}`",
        f"- best speedup vs baseline: `{summary['best_speedup_vs_baseline']:.6f}`",
        "",
        "| mode | vtcm_size_mb | status | latency_ms | response_text | log_path |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['mode']} | {row['vtcm_size_mb']} | {row['status']} | {row['latency_ms']} | {row['response_text']} | {row['log_path']} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    speedup_text = f"{float(summary['best_speedup_vs_baseline']):.6f}"
    parts = [
        "<html><body>",
        "<h1>Gemma270 NPU HTP+VTCM Combo Sweep</h1>",
        "<ul>",
        f"<li>baseline_mode: <code>{escape(str(summary['baseline_mode']))}</code></li>",
        f"<li>baseline_vtcm_size_mb: <code>{escape(str(summary['baseline_vtcm_size_mb']))}</code></li>",
        f"<li>best_mode: <code>{escape(str(summary['best_mode']))}</code></li>",
        f"<li>best_vtcm_size_mb: <code>{escape(str(summary['best_vtcm_size_mb']))}</code></li>",
        f"<li>best_latency_ms: <code>{escape(str(summary['best_latency_ms']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{escape(speedup_text)}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>mode</th><th>vtcm_size_mb</th><th>status</th><th>latency_ms</th><th>response_text</th><th>log_path</th></tr>",
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{escape(str(row['mode']))}</td>"
            f"<td>{escape(str(row['vtcm_size_mb']))}</td>"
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


def _parse_vtcm_sizes(raw_value: str) -> tuple[int, ...]:
    sizes = []
    for item in raw_value.split(","):
        item = item.strip()
        if not item:
            continue
        size = int(item)
        if size < 0:
            raise ValueError(f"VTCM sizes must be non-negative, got {size}")
        sizes.append(size)
    if not sizes:
        raise ValueError("At least one VTCM size must be provided")
    return tuple(sizes)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument(
        "--modes",
        default="default,sustained_high_performance,burst,high_performance,balanced",
    )
    parser.add_argument("--vtcm-sizes-mb", default="0,2,4,8")
    parser.add_argument("--baseline-mode", default="default")
    parser.add_argument("--baseline-vtcm-size-mb", type=int, default=0)
    parser.add_argument("--prompt", default="Reply exactly with OK.")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    rows = run_combo_sweep(
        output_dir=output_dir,
        modes=_parse_modes(args.modes),
        vtcm_sizes_mb=_parse_vtcm_sizes(args.vtcm_sizes_mb),
        prompt=args.prompt,
    )
    summary = build_summary(
        rows,
        baseline_mode=args.baseline_mode,
        baseline_vtcm_size_mb=args.baseline_vtcm_size_mb,
    )
    write_report(output_dir, summary, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
