#!/usr/bin/env python3
"""Run a bounded live FastVLM cold-versus-warm manifest study on the connected device."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from statistics import fmean
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import run_manifest_pipeline  # noqa: E402
from executor.manifests import BenchmarkRunManifest, StageExecutionSpec  # noqa: E402
from executor.workloads import build_live_scheduler_candidate_manifests  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--warm-repeat-count", type=int, default=2)
    parser.add_argument("--live-image-path", type=Path)
    parser.add_argument("--app-apk-path", type=Path)
    parser.add_argument("--test-apk-path", type=Path)
    return parser.parse_args(argv)


def select_vlm_manifests() -> list[BenchmarkRunManifest]:
    candidates = build_live_scheduler_candidate_manifests()["vlm_one_shot"]
    expected = ["vlm-one-shot-cpu-small", "vlm-one-shot-npu-small"]
    manifests: list[BenchmarkRunManifest] = []
    for manifest_id in expected:
        manifest = next((item for item in candidates if item.manifest_id == manifest_id), None)
        if manifest is None:
            raise RuntimeError(f"Missing retained VLM manifest in live candidate set: {manifest_id}")
        manifests.append(manifest)
    return manifests


def run_study(
    *,
    manifests: list[BenchmarkRunManifest],
    output_dir: Path,
    warm_repeat_count: int,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> list[dict[str, object]]:
    if warm_repeat_count < 1:
        raise ValueError(f"--warm-repeat-count must be >= 1, got {warm_repeat_count}")
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    for manifest in manifests:
        total_runs = 1 + warm_repeat_count
        for run_index in range(total_runs):
            run_kind = "cold" if run_index == 0 else "warm"
            result = run_manifest_pipeline(
                manifest=manifest,
                logs_dir=logs_dir / manifest.manifest_id / f"run_{run_index:02d}_{run_kind}",
                image_host_path=image_host_path,
                app_apk_path=app_apk_path,
                test_apk_path=test_apk_path,
            )
            primary_stage_id = next(
                (
                    stage.stage_id
                    for stage in manifest.stages
                    if stage.stage_id.startswith("fastvlm.")
                ),
                manifest.stages[0].stage_id,
            )
            rows.append(
                {
                    "manifest_id": manifest.manifest_id,
                    "backend": primary_stage_id.rsplit(".", 1)[-1],
                    "run_kind": run_kind,
                    "run_index": run_index,
                    "status": result.status,
                    "total_latency_ms": float(result.total_latency_ms),
                    "primary_latency_ms": float(result.metadata.get("primary_latency_ms", 0.0)),
                    "validation_latency_ms": float(result.metadata.get("validation_latency_ms", 0.0)),
                    "semantic_pass": bool(result.metadata.get("semantic_pass", False)),
                    "output_text": result.output_text,
                    "log_dir": str(logs_dir / manifest.manifest_id / f"run_{run_index:02d}_{run_kind}"),
                }
            )
    return rows


def build_summary(rows: list[dict[str, object]]) -> dict[str, object]:
    manifests = sorted({str(row["manifest_id"]) for row in rows})
    failing_rows = [row for row in rows if str(row["status"]) != "pass"]
    manifest_summary: dict[str, dict[str, object]] = {}
    best_cold_manifest_id = None
    best_warm_manifest_id = None
    best_cold_latency = None
    best_warm_latency = None

    for manifest_id in manifests:
        manifest_rows = [row for row in rows if str(row["manifest_id"]) == manifest_id]
        cold_row = next((row for row in manifest_rows if str(row["run_kind"]) == "cold"), None)
        warm_rows = [row for row in manifest_rows if str(row["run_kind"]) == "warm"]
        if cold_row is None or not warm_rows:
            raise ValueError(f"Manifest {manifest_id!r} is missing cold/warm rows")
        cold_total = float(cold_row["total_latency_ms"])
        warm_total = fmean(float(row["total_latency_ms"]) for row in warm_rows)
        cold_primary = float(cold_row["primary_latency_ms"])
        warm_primary = fmean(float(row["primary_latency_ms"]) for row in warm_rows)
        manifest_summary[manifest_id] = {
            "backend": str(cold_row["backend"]),
            "cold_total_latency_ms": cold_total,
            "warm_total_latency_ms": warm_total,
            "cold_primary_latency_ms": cold_primary,
            "warm_primary_latency_ms": warm_primary,
            "cold_validation_latency_ms": float(cold_row["validation_latency_ms"]),
            "warm_validation_latency_ms": fmean(
                float(row["validation_latency_ms"]) for row in warm_rows
            ),
            "warm_total_speedup": cold_total / warm_total if warm_total > 0.0 else 0.0,
            "warm_primary_speedup": cold_primary / warm_primary if warm_primary > 0.0 else 0.0,
            "semantic_pass_all_runs": all(bool(row.get("semantic_pass", True)) for row in manifest_rows),
        }
        if best_cold_latency is None or cold_total < best_cold_latency:
            best_cold_latency = cold_total
            best_cold_manifest_id = manifest_id
        if best_warm_latency is None or warm_total < best_warm_latency:
            best_warm_latency = warm_total
            best_warm_manifest_id = manifest_id

    return {
        "status": "pass" if not failing_rows else "fail",
        "manifest_count": len(manifests),
        "run_count": len(rows),
        "best_cold_manifest_id": best_cold_manifest_id,
        "best_warm_manifest_id": best_warm_manifest_id,
        "manifests": manifest_summary,
    }


def write_report(output_dir: Path, summary: dict[str, object], rows: list[dict[str, object]]) -> None:
    payload = {"summary": summary, "rows": rows}
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# FastVLM Warm-State Study",
        "",
        f"- status: `{summary['status']}`",
        f"- manifest count: `{summary['manifest_count']}`",
        f"- run count: `{summary['run_count']}`",
        f"- best cold manifest: `{summary['best_cold_manifest_id']}`",
        f"- best warm manifest: `{summary['best_warm_manifest_id']}`",
        "",
        "## Manifest Summary",
        "",
        "| manifest_id | backend | cold_total_ms | warm_total_ms | cold_primary_ms | warm_primary_ms | warm_total_speedup | warm_primary_speedup |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for manifest_id, manifest in summary["manifests"].items():
        lines.append(
            f"| {manifest_id} | {manifest['backend']} | {manifest['cold_total_latency_ms']} | "
            f"{manifest['warm_total_latency_ms']} | {manifest['cold_primary_latency_ms']} | "
            f"{manifest['warm_primary_latency_ms']} | {manifest['warm_total_speedup']:.6f} | "
            f"{manifest['warm_primary_speedup']:.6f} |"
        )
    lines.extend(["", "## Runs", ""])
    for row in rows:
        lines.append(
            f"- `{row['manifest_id']}` run_kind=`{row['run_kind']}` run_index=`{row['run_index']}` "
            f"status=`{row['status']}` total_ms=`{row['total_latency_ms']}` "
            f"primary_ms=`{row['primary_latency_ms']}` validation_ms=`{row['validation_latency_ms']}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    summary_rows = []
    for manifest_id, manifest in summary["manifests"].items():
        summary_rows.append(
            "<tr>"
            f"<td><code>{html.escape(str(manifest_id))}</code></td>"
            f"<td>{html.escape(str(manifest['backend']))}</td>"
            f"<td>{html.escape(str(manifest['cold_total_latency_ms']))}</td>"
            f"<td>{html.escape(str(manifest['warm_total_latency_ms']))}</td>"
            f"<td>{html.escape(str(manifest['cold_primary_latency_ms']))}</td>"
            f"<td>{html.escape(str(manifest['warm_primary_latency_ms']))}</td>"
            f"<td>{float(manifest['warm_total_speedup']):.6f}</td>"
            f"<td>{float(manifest['warm_primary_speedup']):.6f}</td>"
            "</tr>"
        )
    doc = "\n".join(
        [
            "<!doctype html>",
            "<html lang=\"en\">",
            "<head>",
            "<meta charset=\"utf-8\">",
            "<title>FastVLM Warm-State Study</title>",
            "<style>body{font-family:sans-serif;margin:2rem;}table{border-collapse:collapse;width:100%;}th,td{border:1px solid #ccc;padding:0.4rem;text-align:left;}th{background:#f2f2f2;}</style>",
            "</head>",
            "<body>",
            "<h1>FastVLM Warm-State Study</h1>",
            f"<p>Status: <strong>{html.escape(str(summary['status']))}</strong></p>",
            f"<p>Best cold manifest: <code>{html.escape(str(summary['best_cold_manifest_id']))}</code></p>",
            f"<p>Best warm manifest: <code>{html.escape(str(summary['best_warm_manifest_id']))}</code></p>",
            "<table>",
            "<thead><tr><th>Manifest</th><th>Backend</th><th>Cold total ms</th><th>Warm total ms</th><th>Cold primary ms</th><th>Warm primary ms</th><th>Warm total speedup</th><th>Warm primary speedup</th></tr></thead>",
            "<tbody>",
            *summary_rows,
            "</tbody>",
            "</table>",
            "</body>",
            "</html>",
            "",
        ]
    )
    (output_dir / "report.html").write_text(doc, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifests = select_vlm_manifests()
    rows = run_study(
        manifests=manifests,
        output_dir=args.output_dir,
        warm_repeat_count=args.warm_repeat_count,
        image_host_path=args.live_image_path,
        app_apk_path=args.app_apk_path,
        test_apk_path=args.test_apk_path,
    )
    summary = build_summary(rows)
    write_report(args.output_dir, summary, rows)
    return 0 if summary["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
