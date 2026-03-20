#!/usr/bin/env python3
"""Run a bounded live FastVLM reset-state manifest study on the connected device."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from statistics import fmean
import sys
import time


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from executor.device_workloads import DeviceWorkloadResult, run_manifest_pipeline  # noqa: E402
from executor.manifests import BenchmarkRunManifest, StageExecutionSpec  # noqa: E402
from executor.workloads import build_live_scheduler_candidate_manifests  # noqa: E402


RESET_STAGE_IDS = ("fastvlm.cpu", "fastvlm.npu")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--repeat-count", type=int, default=3)
    parser.add_argument("--cooldown-seconds", type=float, default=0.0)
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


def _safe_run_manifest_pipeline(
    *,
    manifest: BenchmarkRunManifest,
    logs_dir: Path,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
    runtime_reset_stage_ids: tuple[str, ...] | None = None,
) -> DeviceWorkloadResult:
    try:
        return run_manifest_pipeline(
            manifest=manifest,
            logs_dir=logs_dir,
            image_host_path=image_host_path,
            app_apk_path=app_apk_path,
            test_apk_path=test_apk_path,
            runtime_reset_stage_ids=runtime_reset_stage_ids,
        )
    except RuntimeError as exc:
        return DeviceWorkloadResult(
            workload_id=manifest.workload_id,
            manifest_id=manifest.manifest_id,
            status="error",
            total_latency_ms=0.0,
            output_text="",
            stages=(),
            metadata={
                "primary_stage_ids": [stage.stage_id for stage in manifest.stages],
                "semantic_pass": False,
                "semantic_checks": [],
                "error": str(exc),
            },
        )


def run_study(
    *,
    manifests: list[BenchmarkRunManifest],
    output_dir: Path,
    repeat_count: int,
    cooldown_seconds: float = 0.0,
    image_host_path: Path | None = None,
    app_apk_path: Path | None = None,
    test_apk_path: Path | None = None,
) -> list[dict[str, object]]:
    if repeat_count < 1:
        raise ValueError(f"--repeat-count must be >= 1, got {repeat_count}")
    rows: list[dict[str, object]] = []
    logs_dir = output_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    for run_index in range(repeat_count):
        for manifest in manifests:
            log_dir = logs_dir / manifest.manifest_id / f"run_{run_index:02d}_reset"
            result = _safe_run_manifest_pipeline(
                manifest=manifest,
                logs_dir=log_dir,
                image_host_path=image_host_path,
                app_apk_path=app_apk_path,
                test_apk_path=test_apk_path,
                runtime_reset_stage_ids=RESET_STAGE_IDS,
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
                    "run_index": run_index,
                    "status": result.status,
                    "total_latency_ms": float(result.total_latency_ms),
                    "primary_latency_ms": float(result.metadata.get("primary_latency_ms", 0.0)),
                    "validation_latency_ms": float(result.metadata.get("validation_latency_ms", 0.0)),
                    "semantic_pass": bool(result.metadata.get("semantic_pass", False)),
                    "output_text": result.output_text,
                    "error": result.metadata.get("error"),
                    "primary_stage_ids": list(result.metadata.get("primary_stage_ids", [])),
                    "log_dir": str(log_dir),
                    "energy_mj": result.metadata.get("energy_mj"),
                    "mean_power_mw": result.metadata.get("mean_power_mw"),
                    "energy_available": result.metadata.get("energy_available", False),
                }
            )
        if cooldown_seconds > 0.0 and run_index != repeat_count - 1:
            time.sleep(cooldown_seconds)
    return rows


def build_summary(rows: list[dict[str, object]]) -> dict[str, object]:
    manifests = sorted({str(row["manifest_id"]) for row in rows})
    failing_rows = [row for row in rows if str(row["status"]) != "pass"]
    manifest_summary: dict[str, dict[str, object]] = {}
    best_reset_manifest_id = None
    best_reset_latency = None

    for manifest_id in manifests:
        manifest_rows = [row for row in rows if str(row["manifest_id"]) == manifest_id]
        pass_rows = [row for row in manifest_rows if str(row["status"]) == "pass"]
        fail_rows = [row for row in manifest_rows if str(row["status"]) != "pass"]
        failure_reasons = sorted(
            {
                str(row["error"])
                for row in fail_rows
                if row.get("error")
            }
        )
        mean_total_latency_ms = (
            fmean(float(row["total_latency_ms"]) for row in pass_rows) if pass_rows else None
        )
        mean_primary_latency_ms = (
            fmean(float(row["primary_latency_ms"]) for row in pass_rows) if pass_rows else None
        )
        mean_validation_latency_ms = (
            fmean(float(row["validation_latency_ms"]) for row in pass_rows) if pass_rows else None
        )
        all_semantic_pass = bool(pass_rows) and all(bool(row.get("semantic_pass")) for row in pass_rows)
        crash_count = sum(
            "rc=139" in str(row.get("error", "")) or "Segmentation fault" in str(row.get("error", ""))
            for row in fail_rows
        )
        manifest_summary[manifest_id] = {
            "backend": str(manifest_rows[0]["backend"]),
            "repeat_count": len(manifest_rows),
            "pass_count": len(pass_rows),
            "fail_count": len(fail_rows),
            "crash_count": crash_count,
            "mean_total_latency_ms": mean_total_latency_ms,
            "mean_primary_latency_ms": mean_primary_latency_ms,
            "mean_validation_latency_ms": mean_validation_latency_ms,
            "all_semantic_pass": all_semantic_pass,
            "failure_reasons": failure_reasons,
        }
        eligible_for_best = len(fail_rows) == 0 and mean_total_latency_ms is not None
        if not eligible_for_best:
            continue
        if best_reset_latency is None or mean_total_latency_ms < best_reset_latency:
            best_reset_latency = mean_total_latency_ms
            best_reset_manifest_id = manifest_id

    if best_reset_manifest_id is None:
        for manifest_id, manifest in manifest_summary.items():
            mean_total_latency_ms = manifest.get("mean_total_latency_ms")
            if mean_total_latency_ms is None:
                continue
            if best_reset_latency is None or float(mean_total_latency_ms) < best_reset_latency:
                best_reset_latency = float(mean_total_latency_ms)
                best_reset_manifest_id = manifest_id

    return {
        "status": "pass" if not failing_rows else "fail",
        "manifest_count": len(manifests),
        "run_count": len(rows),
        "repeat_count": max((int(row["run_index"]) for row in rows), default=-1) + 1,
        "best_reset_manifest_id": best_reset_manifest_id,
        "reset_stage_ids": list(RESET_STAGE_IDS),
        "manifests": manifest_summary,
    }


def write_report(output_dir: Path, summary: dict[str, object], rows: list[dict[str, object]]) -> None:
    payload = {"summary": summary, "rows": rows}
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# FastVLM Reset-State Study",
        "",
        f"- status: `{summary['status']}`",
        f"- manifest count: `{summary['manifest_count']}`",
        f"- run count: `{summary['run_count']}`",
        f"- repeat count: `{summary['repeat_count']}`",
        f"- reset stage ids: `{summary['reset_stage_ids']}`",
        f"- best reset manifest: `{summary['best_reset_manifest_id']}`",
        "",
        "## Manifest Summary",
        "",
        "| manifest_id | backend | pass_count | fail_count | crash_count | mean_total_ms | mean_primary_ms | mean_validation_ms | all_semantic_pass | energy_mj | mean_power_mw |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
    ]
    for manifest_id, manifest in summary["manifests"].items():
        lines.append(
            f"| {manifest_id} | {manifest['backend']} | {manifest['pass_count']} | "
            f"{manifest['fail_count']} | {manifest['crash_count']} | {manifest['mean_total_latency_ms']} | "
            f"{manifest['mean_primary_latency_ms']} | {manifest['mean_validation_latency_ms']} | "
            f"{manifest['all_semantic_pass']} | N/A | N/A |"
        )
        if manifest["failure_reasons"]:
            lines.append(
                f"|  | failure_reasons |  |  |  | {', '.join(str(item) for item in manifest['failure_reasons'])} |  |  |  |  |  |"
            )
    lines.extend(["", "## Runs", ""])
    for row in rows:
        lines.append(
            f"- `{row['manifest_id']}` run_index=`{row['run_index']}` status=`{row['status']}` "
            f"total_ms=`{row['total_latency_ms']}` primary_ms=`{row['primary_latency_ms']}` "
            f"validation_ms=`{row['validation_latency_ms']}` "
            f"energy_mj=`{row.get('energy_mj', 'N/A')}` mean_power_mw=`{row.get('mean_power_mw', 'N/A')}` "
            f"error=`{row['error']}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    summary_rows = []
    for manifest_id, manifest in summary["manifests"].items():
        summary_rows.append(
            "<tr>"
            f"<td><code>{html.escape(str(manifest_id))}</code></td>"
            f"<td>{html.escape(str(manifest['backend']))}</td>"
            f"<td>{int(manifest['pass_count'])}</td>"
            f"<td>{int(manifest['fail_count'])}</td>"
            f"<td>{int(manifest['crash_count'])}</td>"
            f"<td>{html.escape(str(manifest['mean_total_latency_ms']))}</td>"
            f"<td>{html.escape(str(manifest['mean_primary_latency_ms']))}</td>"
            f"<td>{html.escape(str(manifest['mean_validation_latency_ms']))}</td>"
            f"<td>{html.escape(str(manifest['all_semantic_pass']))}</td>"
            f"<td>N/A</td>"
            f"<td>N/A</td>"
            "</tr>"
        )
    doc = "\n".join(
        [
            "<!doctype html>",
            "<html lang=\"en\">",
            "<head>",
            "<meta charset=\"utf-8\">",
            "<title>FastVLM Reset-State Study</title>",
            "<style>body{font-family:sans-serif;margin:2rem;}table{border-collapse:collapse;width:100%;}th,td{border:1px solid #ccc;padding:0.4rem;text-align:left;}th{background:#f2f2f2;}</style>",
            "</head>",
            "<body>",
            "<h1>FastVLM Reset-State Study</h1>",
            f"<p>Status: <strong>{html.escape(str(summary['status']))}</strong></p>",
            f"<p>Best reset manifest: <code>{html.escape(str(summary['best_reset_manifest_id']))}</code></p>",
            f"<p>Reset stage ids: <code>{html.escape(', '.join(summary['reset_stage_ids']))}</code></p>",
            "<table>",
            "<thead><tr><th>Manifest</th><th>Backend</th><th>Passes</th><th>Fails</th><th>Crashes</th><th>Mean total ms</th><th>Mean primary ms</th><th>Mean validation ms</th><th>All semantic pass</th><th>energy_mj</th><th>mean_power_mw</th></tr></thead>",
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
        repeat_count=args.repeat_count,
        cooldown_seconds=args.cooldown_seconds,
        image_host_path=args.live_image_path,
        app_apk_path=args.app_apk_path,
        test_apk_path=args.test_apk_path,
    )
    summary = build_summary(rows)
    write_report(args.output_dir, summary, rows)
    return 0 if summary["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
