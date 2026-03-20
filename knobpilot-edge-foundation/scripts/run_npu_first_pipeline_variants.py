#!/usr/bin/env python3
"""Run retained NPU-first voice/RAG pipeline variants with calibrated stage tuning."""

from __future__ import annotations

import argparse
from dataclasses import replace
from html import escape
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import run_manifest_pipeline
from executor.manifests import BenchmarkRunManifest
from executor.workloads import build_candidate_workload_manifests


HTP_ENV_NAME = "LITERT_LM_QNN_HTP_PERFORMANCE_MODE"
VTCM_ENV_NAME = "LITERT_LM_QNN_VTCM_SIZE_MB"


def build_variant_manifests(workload_id: str) -> tuple[BenchmarkRunManifest, ...]:
    manifests = build_candidate_workload_manifests()[workload_id]
    if workload_id == "voice_assistant":
        baseline_id = "voice-assistant-hybrid-small"
        tuned_stage_id = "gemma270.npu"
        variant_specs = (
            ("voice-default", None),
            ("voice-vtcm-8mb", {VTCM_ENV_NAME: "8"}),
            ("voice-htp-burst", {HTP_ENV_NAME: "burst"}),
            ("voice-htp-burst-vtcm-8mb", {HTP_ENV_NAME: "burst", VTCM_ENV_NAME: "8"}),
        )
    elif workload_id == "multimodal_rag":
        baseline_id = "multimodal-rag-mixed-cpu"
        tuned_stage_id = "gemma270.npu"
        variant_specs = (
            ("rag-default", None),
            ("rag-vtcm-8mb", {VTCM_ENV_NAME: "8"}),
            ("rag-htp-burst", {HTP_ENV_NAME: "burst"}),
            ("rag-htp-burst-vtcm-8mb", {HTP_ENV_NAME: "burst", VTCM_ENV_NAME: "8"}),
        )
    else:
        raise ValueError(f"Unsupported workload_id {workload_id!r}")
    baseline = next((manifest for manifest in manifests if manifest.manifest_id == baseline_id), None)
    if baseline is None:
        raise ValueError(f"Baseline manifest {baseline_id!r} not found for {workload_id}")
    return tuple(_variant_manifest(baseline, variant_id, tuned_stage_id, env) for variant_id, env in variant_specs)


def _variant_manifest(
    baseline: BenchmarkRunManifest,
    variant_id: str,
    stage_id: str,
    env_exports: dict[str, str] | None,
) -> BenchmarkRunManifest:
    metadata = dict(baseline.metadata)
    stage_tuning = dict(metadata.get("stage_tuning", {}))
    if env_exports:
        stage_tuning[stage_id] = {"env_exports": dict(env_exports)}
    elif stage_id in stage_tuning:
        stage_tuning.pop(stage_id)
    metadata["stage_tuning"] = stage_tuning
    metadata["variant_id"] = variant_id
    return replace(baseline, manifest_id=f"{baseline.manifest_id}-{variant_id}", metadata=metadata)


def run_variant_experiment(*, workload_id: str, output_dir: Path) -> dict[str, object]:
    manifests = build_variant_manifests(workload_id)
    rows: list[dict[str, object]] = []
    for manifest in manifests:
        variant_id = str(manifest.metadata["variant_id"])
        logs_dir = output_dir / "logs" / variant_id
        result = run_manifest_pipeline(manifest=manifest, logs_dir=logs_dir)
        rows.append(
            {
                "variant_id": variant_id,
                "manifest_id": manifest.manifest_id,
                "status": result.status,
                "latency_ms": result.total_latency_ms,
                "primary_stage_ids": result.metadata.get("primary_stage_ids"),
                "semantic_pass": result.metadata.get("semantic_pass"),
                "logs_dir": str(logs_dir),
            }
        )
    summary = build_summary(rows)
    payload = {"status": summary["status"], "summary": summary, "rows": rows}
    write_report(output_dir, payload)
    return payload


def build_summary(rows: list[dict[str, object]]) -> dict[str, object]:
    if not rows:
        raise ValueError("Pipeline variant experiment produced no rows")
    baseline = rows[0]
    baseline_latency = float(baseline["latency_ms"])
    passing_rows = [row for row in rows if row["status"] == "pass"]
    if not passing_rows:
        raise ValueError("No passing rows in pipeline variant experiment")
    best = min(passing_rows, key=lambda row: float(row["latency_ms"]))
    return {
        "status": "pass" if all(row["status"] == "pass" for row in rows) else "fail",
        "baseline_variant_id": str(baseline["variant_id"]),
        "baseline_latency_ms": baseline_latency,
        "best_variant_id": str(best["variant_id"]),
        "best_latency_ms": float(best["latency_ms"]),
        "best_speedup_vs_baseline": baseline_latency / float(best["latency_ms"]),
        "row_count": len(rows),
        "pass_row_count": len(passing_rows),
    }


def write_report(output_dir: Path, payload: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = payload["summary"]
    rows = payload["rows"]
    (output_dir / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    (output_dir / "report.md").write_text(_render_markdown(summary, rows), encoding="utf-8")
    (output_dir / "report.html").write_text(_render_html(summary, rows), encoding="utf-8")


def _render_markdown(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    pass_row_count = summary.get("pass_row_count", summary.get("row_count", len(rows)))
    row_count = summary.get("row_count", len(rows))
    lines = [
        "# NPU-First Pipeline Variants",
        "",
        f"- baseline variant: `{summary['baseline_variant_id']}`",
        f"- best variant: `{summary['best_variant_id']}`",
        f"- best speedup vs baseline: `{summary['best_speedup_vs_baseline']:.6f}`",
        f"- pass rows: `{pass_row_count}/{row_count}`",
        "",
        "| variant_id | status | latency_ms | semantic_pass | logs_dir |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row.get('variant_id')} | {row.get('status')} | {row.get('latency_ms')} | {row.get('semantic_pass')} | {row.get('logs_dir')} |"
        )
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object], rows: list[dict[str, object]]) -> str:
    speedup_text = f"{float(summary['best_speedup_vs_baseline']):.6f}"
    pass_row_count = summary.get("pass_row_count", summary.get("row_count", len(rows)))
    row_count = summary.get("row_count", len(rows))
    parts = [
        "<html><body>",
        "<h1>NPU-First Pipeline Variants</h1>",
        "<ul>",
        f"<li>baseline_variant_id: <code>{escape(str(summary['baseline_variant_id']))}</code></li>",
        f"<li>best_variant_id: <code>{escape(str(summary['best_variant_id']))}</code></li>",
        f"<li>best_speedup_vs_baseline: <code>{escape(speedup_text)}</code></li>",
        f"<li>pass_row_count: <code>{escape(str(pass_row_count))}</code> / <code>{escape(str(row_count))}</code></li>",
        "</ul>",
        "<table border='1'>",
        "<tr><th>variant_id</th><th>status</th><th>latency_ms</th><th>semantic_pass</th><th>logs_dir</th></tr>",
    ]
    for row in rows:
        parts.append(
            "<tr>"
            f"<td>{escape(str(row.get('variant_id')))}</td>"
            f"<td>{escape(str(row.get('status')))}</td>"
            f"<td>{escape(str(row.get('latency_ms')))}</td>"
            f"<td>{escape(str(row.get('semantic_pass')))}</td>"
            f"<td>{escape(str(row.get('logs_dir')))}</td>"
            "</tr>"
        )
    parts.extend(["</table>", "</body></html>"])
    return "\n".join(parts) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--workload-id", choices=("voice_assistant", "multimodal_rag"), required=True)
    args = parser.parse_args(argv)
    output_dir = Path(args.output_dir)
    payload = run_variant_experiment(workload_id=args.workload_id, output_dir=output_dir)
    if not (output_dir / "report.json").is_file():
        write_report(output_dir, payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
