"""Exhaustive knob sweep utilities for KnobPilot-Edge."""

from __future__ import annotations

from csv import DictWriter
from html import escape
from itertools import product
import json
from pathlib import Path

from executor.manifests import BenchmarkRunManifest, RuntimeStateSnapshot, StageExecutionSpec
from scheduler.planner import SupportAwareScheduler


WORKLOAD_STAGE_OPTIONS: dict[str, tuple[tuple[str, ...], ...]] = {
    "vlm_one_shot": (
        ("fastvlm.cpu", "fastvlm.npu"),
    ),
    "voice_assistant": (
        ("whisper.cpu", "whisper.npu"),
        ("gemma270.cpu", "gemma270.npu", "gemma1b.cpu", "gemma1b.npu"),
    ),
    "multimodal_rag": (
        ("fastvlm.cpu", "fastvlm.npu"),
        ("embeddinggemma.cpu", "embeddinggemma.gpu"),
        ("gemma270.cpu", "gemma270.npu", "gemma1b.cpu", "gemma1b.npu"),
    ),
}

BASELINE_SIGNATURES: dict[str, tuple[tuple[str, str], ...]] = {
    "vlm_one_shot": (
        ("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),
    ),
    "voice_assistant": (
        ("whisper.cpu", "whisper.chunk1.overlap_small"),
        ("gemma270.cpu", "gemma.greedy.ctx1024.out32"),
    ),
    "multimodal_rag": (
        ("fastvlm.cpu", "fastvlm.img512.tokens96.frames1"),
        ("embeddinggemma.cpu", "embedding.topk8.rerank4.chunk256"),
        ("gemma270.cpu", "gemma.greedy.ctx1024.out32"),
    ),
}


def build_default_runtime_states() -> dict[str, RuntimeStateSnapshot]:
    return {
        "nominal": RuntimeStateSnapshot(queue_depth=0, thermal_headroom=1.0, hot_stage_ids=()),
        "warm_cache": RuntimeStateSnapshot(
            queue_depth=0,
            thermal_headroom=1.0,
            hot_stage_ids=("fastvlm.npu", "gemma270.npu", "embeddinggemma.gpu"),
        ),
        "thermal_pressure": RuntimeStateSnapshot(
            queue_depth=1,
            thermal_headroom=0.45,
            hot_stage_ids=(),
        ),
        "queue_backlog": RuntimeStateSnapshot(
            queue_depth=3,
            thermal_headroom=0.75,
            hot_stage_ids=(),
        ),
    }


def build_exhaustive_workload_manifests(
    *,
    registry: dict[str, object],
    catalog: object,
) -> dict[str, list[BenchmarkRunManifest]]:
    manifests_by_workload: dict[str, list[BenchmarkRunManifest]] = {}
    for workload_id, stage_options in WORKLOAD_STAGE_OPTIONS.items():
        manifests: list[BenchmarkRunManifest] = []
        for stage_ids in product(*stage_options):
            variant_choices = [
                catalog.variants_for_family(registry[stage_id].family) for stage_id in stage_ids
            ]
            for variants in product(*variant_choices):
                stages = tuple(
                    StageExecutionSpec(stage_id=stage_id, variant_id=variant.variant_id)
                    for stage_id, variant in zip(stage_ids, variants)
                )
                manifest = BenchmarkRunManifest(
                    manifest_id=_manifest_id(workload_id=workload_id, stages=stages),
                    workload_id=workload_id,
                    stages=stages,
                    warmup_runs=0,
                    measured_runs=0,
                    metadata={
                        "policy": _classify_policy(workload_id=workload_id, stages=stages),
                        "generator": "exhaustive_knob_sweep",
                    },
                )
                manifest.validate(registry=registry, catalog=catalog)
                manifests.append(manifest)
        manifests_by_workload[workload_id] = manifests
    return manifests_by_workload


def run_knob_sweep(
    *,
    manifests_by_workload: dict[str, list[BenchmarkRunManifest]],
    runtime_states: dict[str, RuntimeStateSnapshot],
    registry: dict[str, object],
    catalog: object,
    scheduler: SupportAwareScheduler,
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for scenario_id, runtime_state in runtime_states.items():
        for workload_id, manifests in manifests_by_workload.items():
            for manifest in manifests:
                estimate = scheduler.simulator.estimate_plan(
                    manifest=manifest,
                    registry=registry,
                    catalog=catalog,
                    runtime_state=runtime_state,
                )
                score = scheduler.score(estimate, runtime_state)
                stages = []
                knobs = {}
                stage_backends = []
                for stage_estimate in estimate.stage_estimates:
                    stage_def = registry[stage_estimate.stage_id]
                    variant = catalog.get(stage_estimate.variant_id)
                    stage_backends.append(stage_estimate.backend)
                    stages.append(
                        {
                            "stage_id": stage_estimate.stage_id,
                            "backend": stage_estimate.backend,
                            "variant_id": stage_estimate.variant_id,
                            "family": stage_def.family,
                            "knobs": dict(variant.knobs),
                            "latency_ms": stage_estimate.latency_ms,
                            "peak_memory_mb": stage_estimate.peak_memory_mb,
                            "transfer_mb": stage_estimate.transfer_mb,
                            "quality_score": stage_estimate.quality_score,
                            "provenance_kind": stage_estimate.provenance_kind,
                            "calibration_source": stage_estimate.calibration_source,
                        }
                    )
                    for key, value in variant.knobs.items():
                        knobs[f"{stage_estimate.stage_id}.{key}"] = value
                rows.append(
                    {
                        "scenario_id": scenario_id,
                        "runtime_state": {
                            "queue_depth": runtime_state.queue_depth,
                            "thermal_headroom": runtime_state.thermal_headroom,
                            "hot_stage_ids": list(runtime_state.hot_stage_ids),
                        },
                        "workload_id": workload_id,
                        "manifest_id": manifest.manifest_id,
                        "policy": str(manifest.metadata.get("policy", "exhaustive")),
                        "stage_backends": stage_backends,
                        "estimate": {
                            "total_latency_ms": estimate.total_latency_ms,
                            "peak_memory_mb": estimate.peak_memory_mb,
                            "total_transfer_mb": estimate.total_transfer_mb,
                            "quality_score": estimate.quality_score,
                            "fully_calibrated": estimate.fully_calibrated,
                            "uncalibrated_stage_ids": list(estimate.uncalibrated_stage_ids),
                            "evidence_sources": list(estimate.evidence_sources),
                        },
                        "score": score,
                        "stages": stages,
                        "knobs": knobs,
                    }
                )
    return rows


def summarize_knob_sweep(rows: list[dict[str, object]]) -> dict[str, object]:
    scenarios: dict[str, dict[str, object]] = {}
    workload_ids = sorted({str(row["workload_id"]) for row in rows})
    for row in rows:
        scenario_id = str(row["scenario_id"])
        workload_id = str(row["workload_id"])
        scenario_payload = scenarios.setdefault(
            scenario_id,
            {
                "runtime_state": row.get("runtime_state", {}),
                "workloads": {},
            },
        )
        workload_rows = scenario_payload["workloads"].setdefault(workload_id, [])
        workload_rows.append(row)

    optimization_targets: list[dict[str, object]] = []
    summarized_scenarios: dict[str, dict[str, object]] = {}
    for scenario_id, scenario_payload in scenarios.items():
        summarized_workloads: dict[str, dict[str, object]] = {}
        for workload_id, workload_rows in scenario_payload["workloads"].items():
            best_by_latency = min(
                workload_rows,
                key=lambda row: (
                    float(row["estimate"]["total_latency_ms"]),
                    -float(row["estimate"]["quality_score"]),
                ),
            )
            best_by_score = max(
                workload_rows,
                key=lambda row: (
                    float(row["score"]),
                    -float(row["estimate"]["total_latency_ms"]),
                ),
            )
            best_by_quality = max(
                workload_rows,
                key=lambda row: (
                    float(row["estimate"]["quality_score"]),
                    -float(row["score"]),
                ),
            )
            baseline_row = next(
                (row for row in workload_rows if str(row["policy"]) == "baseline"),
                None,
            )
            frontier = _latency_quality_frontier(workload_rows)
            top_speedups = _top_speedups_vs_baseline(workload_rows, baseline_row)
            workload_summary = {
                "manifest_count": len(workload_rows),
                "baseline_manifest_id": None if baseline_row is None else baseline_row["manifest_id"],
                "best_by_latency": _compact_row(best_by_latency),
                "best_by_score": _compact_row(best_by_score),
                "best_by_quality": _compact_row(best_by_quality),
                "latency_quality_frontier_count": len(frontier),
                "latency_quality_frontier": [_compact_row(row) for row in frontier[:10]],
                "top_speedups_vs_baseline": top_speedups,
            }
            if baseline_row is not None:
                baseline_latency = float(baseline_row["estimate"]["total_latency_ms"])
                workload_summary["best_latency_speedup_vs_baseline"] = (
                    baseline_latency / float(best_by_latency["estimate"]["total_latency_ms"])
                )
                workload_summary["best_score_speedup_vs_baseline"] = (
                    baseline_latency / float(best_by_score["estimate"]["total_latency_ms"])
                )
            else:
                workload_summary["best_latency_speedup_vs_baseline"] = None
                workload_summary["best_score_speedup_vs_baseline"] = None
            summarized_workloads[workload_id] = workload_summary
        summarized_scenarios[scenario_id] = {
            "runtime_state": scenario_payload["runtime_state"],
            "workloads": summarized_workloads,
        }

    nominal = summarized_scenarios.get("nominal", {})
    warm_cache = summarized_scenarios.get("warm_cache", {})
    thermal = summarized_scenarios.get("thermal_pressure", {})
    queue = summarized_scenarios.get("queue_backlog", {})
    for workload_id in workload_ids:
        nominal_latency = _scenario_workload_latency(nominal, workload_id)
        warm_latency = _scenario_workload_latency(warm_cache, workload_id)
        thermal_latency = _scenario_workload_latency(thermal, workload_id)
        queue_latency = _scenario_workload_latency(queue, workload_id)
        if nominal_latency is None:
            continue
        if warm_latency is not None and warm_latency < nominal_latency:
            optimization_targets.append(
                {
                    "type": "warm_cache_gain",
                    "workload_id": workload_id,
                    "magnitude": round(nominal_latency / warm_latency, 6),
                    "detail": f"Warm-cache best latency improves {nominal_latency / warm_latency:.3f}x versus nominal.",
                }
            )
        if thermal_latency is not None and thermal_latency > nominal_latency:
            optimization_targets.append(
                {
                    "type": "thermal_pressure_penalty",
                    "workload_id": workload_id,
                    "magnitude": round(thermal_latency / nominal_latency, 6),
                    "detail": f"Thermal pressure slows best latency by {thermal_latency / nominal_latency:.3f}x versus nominal.",
                }
            )
        if queue_latency is not None and queue_latency > nominal_latency:
            optimization_targets.append(
                {
                    "type": "queue_backlog_penalty",
                    "workload_id": workload_id,
                    "magnitude": round(queue_latency / nominal_latency, 6),
                    "detail": f"Queue backlog slows best latency by {queue_latency / nominal_latency:.3f}x versus nominal.",
                }
            )
    optimization_targets.sort(key=lambda item: float(item["magnitude"]), reverse=True)

    return {
        "scenario_count": len(summarized_scenarios),
        "workload_count": len(workload_ids),
        "row_count": len(rows),
        "scenarios": summarized_scenarios,
        "optimization_targets": optimization_targets[:10],
    }


def write_knob_sweep_report(
    *,
    output_dir: Path,
    summary: dict[str, object],
    rows: list[dict[str, object]],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    _write_surface_csv(output_dir=output_dir, rows=rows)
    _write_markdown_report(output_dir=output_dir, summary=summary)
    _write_html_report(output_dir=output_dir, summary=summary)


def _manifest_id(*, workload_id: str, stages: tuple[StageExecutionSpec, ...]) -> str:
    encoded = "__".join(f"{stage.stage_id}@{stage.variant_id}" for stage in stages)
    return f"{workload_id}__{encoded}"


def _classify_policy(
    *,
    workload_id: str,
    stages: tuple[StageExecutionSpec, ...],
) -> str:
    signature = tuple((stage.stage_id, stage.variant_id) for stage in stages)
    if signature == BASELINE_SIGNATURES[workload_id]:
        return "baseline"
    backends = [stage.stage_id.rsplit(".", 1)[-1] for stage in stages]
    if all(backend == "cpu" for backend in backends):
        return "all_cpu"
    if "gpu" in backends and "npu" not in backends:
        return "gpu_accel"
    if "npu" in backends:
        return "accelerated"
    return "exhaustive"


def _latency_quality_frontier(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    ordered = sorted(
        rows,
        key=lambda row: (
            float(row["estimate"]["total_latency_ms"]),
            -float(row["estimate"]["quality_score"]),
        ),
    )
    frontier: list[dict[str, object]] = []
    best_quality = -1.0
    for row in ordered:
        quality = float(row["estimate"]["quality_score"])
        if quality > best_quality:
            frontier.append(row)
            best_quality = quality
    return frontier


def _top_speedups_vs_baseline(
    rows: list[dict[str, object]],
    baseline_row: dict[str, object] | None,
) -> list[dict[str, object]]:
    if baseline_row is None:
        return []
    baseline_latency = float(baseline_row["estimate"]["total_latency_ms"])
    candidates = []
    for row in rows:
        candidate_latency = float(row["estimate"]["total_latency_ms"])
        if candidate_latency <= 0.0:
            continue
        candidates.append(
            {
                "manifest_id": row["manifest_id"],
                "policy": row["policy"],
                "speedup_vs_baseline": round(baseline_latency / candidate_latency, 6),
                "latency_ms": candidate_latency,
                "quality_score": float(row["estimate"]["quality_score"]),
            }
        )
    candidates.sort(key=lambda item: float(item["speedup_vs_baseline"]), reverse=True)
    return candidates[:5]


def _compact_row(row: dict[str, object]) -> dict[str, object]:
    return {
        "manifest_id": row["manifest_id"],
        "policy": row["policy"],
        "score": row["score"],
        "latency_ms": row["estimate"]["total_latency_ms"],
        "peak_memory_mb": row["estimate"]["peak_memory_mb"],
        "quality_score": row["estimate"]["quality_score"],
        "stage_backends": row["stage_backends"],
        "knobs": row["knobs"],
    }


def _scenario_workload_latency(scenario_payload: dict[str, object], workload_id: str) -> float | None:
    if not scenario_payload:
        return None
    workload = scenario_payload.get("workloads", {}).get(workload_id)
    if workload is None:
        return None
    return float(workload["best_by_latency"]["latency_ms"])


def _write_surface_csv(*, output_dir: Path, rows: list[dict[str, object]]) -> None:
    fieldnames = [
        "scenario_id",
        "workload_id",
        "manifest_id",
        "policy",
        "score",
        "total_latency_ms",
        "peak_memory_mb",
        "total_transfer_mb",
        "quality_score",
        "fully_calibrated",
        "stage_backends",
        "knobs_json",
        "stages_json",
        "evidence_sources_json",
    ]
    with (output_dir / "surface.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            estimate = row["estimate"]
            writer.writerow(
                {
                    "scenario_id": row["scenario_id"],
                    "workload_id": row["workload_id"],
                    "manifest_id": row["manifest_id"],
                    "policy": row["policy"],
                    "score": row["score"],
                    "total_latency_ms": estimate["total_latency_ms"],
                    "peak_memory_mb": estimate["peak_memory_mb"],
                    "total_transfer_mb": estimate.get("total_transfer_mb", 0.0),
                    "quality_score": estimate["quality_score"],
                    "fully_calibrated": estimate.get("fully_calibrated", False),
                    "stage_backends": json.dumps(row["stage_backends"], sort_keys=True),
                    "knobs_json": json.dumps(row["knobs"], sort_keys=True),
                    "stages_json": json.dumps(row.get("stages", []), sort_keys=True),
                    "evidence_sources_json": json.dumps(
                        estimate.get("evidence_sources", []),
                        sort_keys=True,
                    ),
                }
            )


def _write_markdown_report(*, output_dir: Path, summary: dict[str, object]) -> None:
    lines = [
        "# KnobPilot Exhaustive Knob Sweep",
        "",
        f"- scenarios: `{summary['scenario_count']}`",
        f"- workloads: `{summary['workload_count']}`",
        f"- evaluated rows: `{summary['row_count']}`",
        "",
        "## Optimization Targets",
        "",
    ]
    for target in summary["optimization_targets"]:
        lines.append(
            f"- `{target['type']}` on `{target['workload_id']}`: "
            f"`{target['magnitude']}`. {target['detail']}"
        )
    if not summary["optimization_targets"]:
        lines.append("- none")
    for scenario_id, scenario_payload in summary["scenarios"].items():
        lines.extend(
            [
                "",
                f"## Scenario `{scenario_id}`",
                "",
                f"- runtime state: `{json.dumps(scenario_payload['runtime_state'], sort_keys=True)}`",
                "",
            ]
        )
        for workload_id, workload_summary in scenario_payload["workloads"].items():
            lines.extend(
                [
                    f"### {workload_id}",
                    "",
                    f"- manifest count: `{workload_summary['manifest_count']}`",
                    f"- baseline manifest: `{workload_summary['baseline_manifest_id']}`",
                    f"- best by latency: `{workload_summary['best_by_latency']['manifest_id']}` "
                    f"latency=`{workload_summary['best_by_latency']['latency_ms']}` "
                    f"quality=`{workload_summary['best_by_latency']['quality_score']}`",
                    f"- best by score: `{workload_summary['best_by_score']['manifest_id']}` "
                    f"score=`{workload_summary['best_by_score']['score']}` "
                    f"latency=`{workload_summary['best_by_score']['latency_ms']}`",
                    f"- best by quality: `{workload_summary['best_by_quality']['manifest_id']}` "
                    f"quality=`{workload_summary['best_by_quality']['quality_score']}`",
                    f"- latency-quality frontier count: `{workload_summary['latency_quality_frontier_count']}`",
                    f"- best latency speedup vs baseline: `{workload_summary['best_latency_speedup_vs_baseline']}`",
                    "",
                    "Top speedups vs baseline:",
                    "",
                ]
            )
            for candidate in workload_summary["top_speedups_vs_baseline"]:
                lines.append(
                    f"- `{candidate['manifest_id']}` speedup=`{candidate['speedup_vs_baseline']}` "
                    f"latency_ms=`{candidate['latency_ms']}` quality=`{candidate['quality_score']}`"
                )
            if not workload_summary["top_speedups_vs_baseline"]:
                lines.append("- none")
            lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_html_report(*, output_dir: Path, summary: dict[str, object]) -> None:
    parts = [
        "<!doctype html>",
        "<html lang=\"en\">",
        "<head>",
        "<meta charset=\"utf-8\">",
        "<title>KnobPilot Exhaustive Knob Sweep</title>",
        "<style>",
        "body{font-family:sans-serif;margin:2rem;line-height:1.4;}",
        "table{border-collapse:collapse;width:100%;margin-bottom:1.5rem;}",
        "th,td{border:1px solid #ccc;padding:0.4rem;text-align:left;vertical-align:top;}",
        "th{background:#f2f2f2;}",
        "code{background:#f7f7f7;padding:0.1rem 0.25rem;}",
        "</style>",
        "</head>",
        "<body>",
        "<h1>KnobPilot Exhaustive Knob Sweep</h1>",
        f"<p>Scenarios: <strong>{escape(str(summary['scenario_count']))}</strong></p>",
        f"<p>Workloads: <strong>{escape(str(summary['workload_count']))}</strong></p>",
        f"<p>Evaluated rows: <strong>{escape(str(summary['row_count']))}</strong></p>",
        "<h2>Optimization Targets</h2>",
        "<ul>",
    ]
    for target in summary["optimization_targets"]:
        parts.append(
            "<li><code>"
            + escape(str(target["type"]))
            + "</code> on <code>"
            + escape(str(target["workload_id"]))
            + "</code>: <strong>"
            + escape(str(target["magnitude"]))
            + "</strong>. "
            + escape(str(target["detail"]))
            + "</li>"
        )
    if not summary["optimization_targets"]:
        parts.append("<li>none</li>")
    parts.append("</ul>")
    for scenario_id, scenario_payload in summary["scenarios"].items():
        parts.extend(
            [
                f"<h2>Scenario <code>{escape(str(scenario_id))}</code></h2>",
                f"<p>Runtime state: <code>{escape(json.dumps(scenario_payload['runtime_state'], sort_keys=True))}</code></p>",
                "<table>",
                "<thead><tr><th>Workload</th><th>Baseline</th><th>Best latency</th><th>Best score</th><th>Best quality</th><th>Frontier count</th><th>Speedup vs baseline</th></tr></thead>",
                "<tbody>",
            ]
        )
        for workload_id, workload_summary in scenario_payload["workloads"].items():
            parts.append(
                "<tr>"
                f"<td><code>{escape(str(workload_id))}</code></td>"
                f"<td><code>{escape(str(workload_summary['baseline_manifest_id']))}</code></td>"
                f"<td><code>{escape(str(workload_summary['best_by_latency']['manifest_id']))}</code><br>lat={escape(str(workload_summary['best_by_latency']['latency_ms']))}</td>"
                f"<td><code>{escape(str(workload_summary['best_by_score']['manifest_id']))}</code><br>score={escape(str(workload_summary['best_by_score']['score']))}</td>"
                f"<td><code>{escape(str(workload_summary['best_by_quality']['manifest_id']))}</code><br>q={escape(str(workload_summary['best_by_quality']['quality_score']))}</td>"
                f"<td>{escape(str(workload_summary['latency_quality_frontier_count']))}</td>"
                f"<td>{escape(str(workload_summary['best_latency_speedup_vs_baseline']))}</td>"
                "</tr>"
            )
        parts.extend(["</tbody>", "</table>"])
    parts.extend(["</body>", "</html>"])
    (output_dir / "report.html").write_text("\n".join(parts) + "\n", encoding="utf-8")
