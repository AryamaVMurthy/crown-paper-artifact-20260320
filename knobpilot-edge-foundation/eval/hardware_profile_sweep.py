"""Simulator-backed hardware profile sweep for KnobPilot-Edge."""

from __future__ import annotations

from csv import DictWriter
from dataclasses import dataclass
from html import escape
import json
from pathlib import Path


@dataclass(frozen=True)
class HardwareProfile:
    profile_id: str
    description: str
    provenance: str
    cpu_latency_scale: float = 1.0
    npu_latency_scale: float = 1.0
    thermal_npu_latency_scale: float | None = None
    transfer_scale: float = 1.0
    peak_memory_scale: float = 1.0


def build_default_hardware_profiles(
    *,
    measured_cpu_thread_speedups: dict[int, float],
    measured_npu_mode_speedups: dict[str, float] | None = None,
    measured_npu_vtcm_speedups: dict[int, float] | None = None,
    measured_cpu_cache_speedups: dict[str, float] | None = None,
    measured_npu_cache_speedups: dict[str, float] | None = None,
    measured_npu_hvx_speedups: dict[int, float] | None = None,
) -> list[HardwareProfile]:
    measured_npu_mode_speedups = measured_npu_mode_speedups or {}
    measured_npu_vtcm_speedups = measured_npu_vtcm_speedups or {}
    measured_cpu_cache_speedups = measured_cpu_cache_speedups or {}
    measured_npu_cache_speedups = measured_npu_cache_speedups or {}
    measured_npu_hvx_speedups = measured_npu_hvx_speedups or {}
    profiles = [
        HardwareProfile(
            profile_id="baseline",
            description="No additional hardware tuning applied.",
            provenance="baseline",
        ),
        HardwareProfile(
            profile_id="doc_modeled_zero_copy",
            description="Model lower handoff overhead using TensorBuffer-style zero-copy sharing.",
            provenance="doc_modeled",
            transfer_scale=0.55,
        ),
        HardwareProfile(
            profile_id="doc_modeled_cache_hot",
            description="Model lower cold-start latency from cache reuse / warm compilation state.",
            provenance="doc_modeled",
            cpu_latency_scale=0.98,
            npu_latency_scale=0.975,
        ),
        HardwareProfile(
            profile_id="doc_modeled_htp_sustained_high_performance",
            description="Model Qualcomm HTP sustained-high-performance mode.",
            provenance="doc_modeled",
            npu_latency_scale=1.03,
            thermal_npu_latency_scale=0.96,
        ),
        HardwareProfile(
            profile_id="doc_modeled_htp_balanced",
            description="Model Qualcomm HTP balanced mode.",
            provenance="doc_modeled",
            npu_latency_scale=1.06,
            thermal_npu_latency_scale=0.985,
            peak_memory_scale=0.98,
        ),
    ]
    for thread_count, speedup in sorted(measured_cpu_thread_speedups.items()):
        if thread_count == 1:
            continue
        profiles.append(
            HardwareProfile(
                profile_id=f"measured_cpu_threads_{thread_count}",
                description=f"Measured CPU thread profile derived from gemma270.cpu at {thread_count} threads.",
                provenance="measured_device",
                cpu_latency_scale=1.0 / float(speedup),
            )
        )
    for mode_name, speedup in sorted(measured_npu_mode_speedups.items()):
        if mode_name == "burst":
            continue
        profiles.append(
            HardwareProfile(
                profile_id=f"measured_npu_htp_{mode_name}",
                description=(
                    "Measured Qualcomm HTP mode profile derived from "
                    f"gemma270.npu with mode={mode_name}."
                ),
                provenance="measured_device",
                npu_latency_scale=1.0 / float(speedup),
            )
        )
    for cache_state, speedup in sorted(measured_cpu_cache_speedups.items()):
        if cache_state == "nocache":
            continue
        profile_suffix = cache_state.removesuffix("_cache")
        profiles.append(
            HardwareProfile(
                profile_id=f"measured_cpu_cache_{profile_suffix}",
                description=(
                    "Measured CPU warm cache profile derived from "
                    f"gemma270.cpu cache state {cache_state}."
                ),
                provenance="measured_device",
                cpu_latency_scale=1.0 / float(speedup),
            )
        )
    for cache_state, speedup in sorted(measured_npu_cache_speedups.items()):
        if cache_state == "nocache":
            continue
        profile_suffix = cache_state.removesuffix("_cache")
        profiles.append(
            HardwareProfile(
                profile_id=f"measured_npu_cache_{profile_suffix}",
                description=(
                    "Measured NPU warm cache profile derived from "
                    f"gemma270.npu cache state {cache_state}."
                ),
                provenance="measured_device",
                npu_latency_scale=1.0 / float(speedup),
            )
        )
    for vtcm_size_mb, speedup in sorted(measured_npu_vtcm_speedups.items()):
        if vtcm_size_mb == 0:
            continue
        profiles.append(
            HardwareProfile(
                profile_id=f"measured_npu_vtcm_{vtcm_size_mb}mb",
                description=(
                    "Measured Qualcomm VTCM profile derived from "
                    f"gemma270.npu with VTCM size {vtcm_size_mb} MB."
                ),
                provenance="measured_device",
                npu_latency_scale=1.0 / float(speedup),
            )
        )
    for num_hvx_threads, speedup in sorted(measured_npu_hvx_speedups.items()):
        if num_hvx_threads == 0:
            continue
        profiles.append(
            HardwareProfile(
                profile_id=f"measured_npu_hvx_{num_hvx_threads}",
                description=(
                    "Measured Qualcomm HVX thread profile derived from "
                    f"gemma270.npu with num_hvx_threads={num_hvx_threads}."
                ),
                provenance="measured_device",
                npu_latency_scale=1.0 / float(speedup),
            )
        )
    return profiles


def apply_hardware_profile(
    row: dict[str, object],
    profile: HardwareProfile,
) -> dict[str, object]:
    runtime_state = dict(row.get("runtime_state", {}))
    thermal_headroom = float(runtime_state.get("thermal_headroom", 1.0))
    tuned = json.loads(json.dumps(row))
    tuned_stages = tuned.get("stages", [])
    total_latency = 0.0
    peak_memory = float(tuned["estimate"]["peak_memory_mb"])
    total_transfer = float(tuned["estimate"].get("total_transfer_mb", 0.0)) * profile.transfer_scale
    for stage in tuned_stages:
        backend = stage.get("backend")
        stage_latency = float(stage["latency_ms"])
        if backend == "cpu":
            stage_latency *= profile.cpu_latency_scale
        elif backend == "npu":
            latency_scale = profile.npu_latency_scale
            if profile.thermal_npu_latency_scale is not None and thermal_headroom < 0.6:
                latency_scale = profile.thermal_npu_latency_scale
            stage_latency *= latency_scale
        stage["latency_ms"] = round(stage_latency, 6)
        total_latency += stage_latency
    if not tuned_stages:
        base_total = float(tuned["estimate"]["total_latency_ms"])
        total_latency = base_total * min(profile.cpu_latency_scale, profile.npu_latency_scale)
    peak_memory *= profile.peak_memory_scale
    transfer_delta_ms = float(tuned["estimate"].get("total_transfer_mb", 0.0)) - total_transfer
    total_latency -= transfer_delta_ms * 0.4
    tuned["estimate"]["total_latency_ms"] = round(total_latency, 6)
    tuned["estimate"]["peak_memory_mb"] = round(peak_memory, 6)
    tuned["estimate"]["total_transfer_mb"] = round(total_transfer, 6)
    evidence_sources = list(tuned["estimate"].get("evidence_sources", []))
    evidence_sources.append(f"profile:{profile.profile_id}")
    tuned["estimate"]["evidence_sources"] = evidence_sources
    tuned["hardware_profile"] = {
        "profile_id": profile.profile_id,
        "description": profile.description,
        "provenance": profile.provenance,
    }
    return tuned


def run_hardware_profile_sweep(
    *,
    base_rows: list[dict[str, object]],
    profiles: list[HardwareProfile],
) -> list[dict[str, object]]:
    return list(iter_hardware_profile_sweep_rows(base_rows=base_rows, profiles=profiles))


def iter_hardware_profile_sweep_rows(
    *,
    base_rows: list[dict[str, object]],
    profiles: list[HardwareProfile],
):
    for row in base_rows:
        for profile in profiles:
            yield apply_hardware_profile(row, profile)


def summarize_hardware_profile_sweep(rows: list[dict[str, object]]) -> dict[str, object]:
    accumulator = _initialize_summary_accumulator()
    for row in rows:
        _update_summary_accumulator(accumulator, row)
    return _finalize_summary_accumulator(accumulator)


def write_hardware_profile_report(
    output_dir: Path,
    summary: dict[str, object],
    rows: list[dict[str, object]],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(
        json.dumps({"summary": summary}, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    _write_surface_csv(output_dir / "surface.csv", rows)
    (output_dir / "report.md").write_text(_render_markdown(summary), encoding="utf-8")
    (output_dir / "report.html").write_text(_render_html(summary), encoding="utf-8")


def write_hardware_profile_report_streaming(
    output_dir: Path,
    rows,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    accumulator = _initialize_summary_accumulator()
    with (output_dir / "surface.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(
            handle,
            fieldnames=[
                "scenario_id",
                "workload_id",
                "manifest_id",
                "hardware_profile_id",
                "hardware_profile_provenance",
                "latency_ms",
                "peak_memory_mb",
                "total_transfer_mb",
                "quality_score",
            ],
        )
        writer.writeheader()
        for row in rows:
            _update_summary_accumulator(accumulator, row)
            writer.writerow(
                {
                    "scenario_id": row.get("scenario_id", ""),
                    "workload_id": row.get("workload_id", ""),
                    "manifest_id": row.get("manifest_id", ""),
                    "hardware_profile_id": row.get("hardware_profile", {}).get("profile_id", ""),
                    "hardware_profile_provenance": row.get("hardware_profile", {}).get(
                        "provenance", ""
                    ),
                    "latency_ms": row.get("estimate", {}).get("total_latency_ms", ""),
                    "peak_memory_mb": row.get("estimate", {}).get("peak_memory_mb", ""),
                    "total_transfer_mb": row.get("estimate", {}).get("total_transfer_mb", ""),
                    "quality_score": row.get("estimate", {}).get("quality_score", ""),
                }
            )
    summary = _finalize_summary_accumulator(accumulator)
    (output_dir / "report.json").write_text(
        json.dumps({"summary": summary}, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_dir / "report.md").write_text(_render_markdown(summary), encoding="utf-8")
    (output_dir / "report.html").write_text(_render_html(summary), encoding="utf-8")
    return summary


def _write_surface_csv(path: Path, rows: list[dict[str, object]]) -> None:
    fieldnames = [
        "scenario_id",
        "workload_id",
        "manifest_id",
        "hardware_profile_id",
        "hardware_profile_provenance",
        "latency_ms",
        "peak_memory_mb",
        "total_transfer_mb",
        "quality_score",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    "scenario_id": row.get("scenario_id", ""),
                    "workload_id": row.get("workload_id", ""),
                    "manifest_id": row.get("manifest_id", ""),
                    "hardware_profile_id": row.get("hardware_profile", {}).get("profile_id", ""),
                    "hardware_profile_provenance": row.get("hardware_profile", {}).get(
                        "provenance", ""
                    ),
                    "latency_ms": row.get("estimate", {}).get("total_latency_ms", ""),
                    "peak_memory_mb": row.get("estimate", {}).get("peak_memory_mb", ""),
                    "total_transfer_mb": row.get("estimate", {}).get("total_transfer_mb", ""),
                    "quality_score": row.get("estimate", {}).get("quality_score", ""),
                }
            )


def _initialize_summary_accumulator() -> dict[str, object]:
    return {"row_count": 0, "scenarios": {}}


def _update_summary_accumulator(accumulator: dict[str, object], row: dict[str, object]) -> None:
    accumulator["row_count"] = int(accumulator["row_count"]) + 1
    scenarios = accumulator["scenarios"]
    scenario_id = str(row["scenario_id"])
    workload_id = str(row["workload_id"])
    workload = scenarios.setdefault(scenario_id, {}).setdefault(
        workload_id,
        {
            "row_count": 0,
            "baseline_row": None,
            "best_row": None,
        },
    )
    workload["row_count"] += 1
    if (
        row.get("hardware_profile", {}).get("profile_id") == "baseline"
        and str(row.get("policy", "")) == "baseline"
        and workload["baseline_row"] is None
    ):
        workload["baseline_row"] = row
    best_row = workload["best_row"]
    if best_row is None:
        workload["best_row"] = row
        return
    current_key = (
        float(row["estimate"]["total_latency_ms"]),
        -float(row["estimate"]["quality_score"]),
    )
    best_key = (
        float(best_row["estimate"]["total_latency_ms"]),
        -float(best_row["estimate"]["quality_score"]),
    )
    if current_key < best_key:
        workload["best_row"] = row


def _finalize_summary_accumulator(accumulator: dict[str, object]) -> dict[str, object]:
    raw_scenarios = accumulator["scenarios"]
    summarized_scenarios: dict[str, object] = {}
    for scenario_id, workload_rows in raw_scenarios.items():
        workload_summary: dict[str, object] = {}
        for workload_id, payload in workload_rows.items():
            baseline_row = payload["baseline_row"]
            best_row = payload["best_row"]
            baseline_latency = (
                float(baseline_row["estimate"]["total_latency_ms"])
                if baseline_row is not None
                else None
            )
            speedup = None
            if baseline_latency is not None and best_row is not None:
                speedup = baseline_latency / float(best_row["estimate"]["total_latency_ms"])
            workload_summary[workload_id] = {
                "row_count": int(payload["row_count"]),
                "baseline_profile_id": None if baseline_row is None else baseline_row["hardware_profile"]["profile_id"],
                "best_profile": {
                    "profile_id": best_row["hardware_profile"]["profile_id"],
                    "provenance": best_row["hardware_profile"]["provenance"],
                    "latency_ms": float(best_row["estimate"]["total_latency_ms"]),
                    "peak_memory_mb": float(best_row["estimate"]["peak_memory_mb"]),
                    "quality_score": float(best_row["estimate"]["quality_score"]),
                    "manifest_id": str(best_row["manifest_id"]),
                },
                "best_speedup_vs_baseline": speedup,
            }
        summarized_scenarios[scenario_id] = {"workloads": workload_summary}
    return {
        "scenario_count": len(raw_scenarios),
        "row_count": int(accumulator["row_count"]),
        "scenarios": summarized_scenarios,
    }


def _render_markdown(summary: dict[str, object]) -> str:
    row_count = summary.get("row_count", "")
    lines = [
        "# Hardware Profile Sweep",
        "",
        f"- scenarios: `{summary['scenario_count']}`",
        f"- evaluated rows: `{row_count}`",
        "",
    ]
    for scenario_id, scenario_payload in summary["scenarios"].items():
        lines.append(f"## Scenario `{scenario_id}`")
        lines.append("")
        for workload_id, workload_summary in scenario_payload["workloads"].items():
            best = workload_summary["best_profile"]
            lines.append(f"- `{workload_id}` best profile: `{best['profile_id']}`")
            lines.append(
                f"  latency=`{best.get('latency_ms', '')}` quality=`{best.get('quality_score', '')}` "
                f"speedup_vs_baseline=`{workload_summary.get('best_speedup_vs_baseline', '')}`"
            )
        lines.append("")
    return "\n".join(lines) + "\n"


def _render_html(summary: dict[str, object]) -> str:
    row_count = summary.get("row_count", "")
    parts = [
        "<html><body>",
        "<h1>Hardware Profile Sweep</h1>",
        f"<p>scenarios: <code>{escape(str(summary['scenario_count']))}</code></p>",
        f"<p>evaluated rows: <code>{escape(str(row_count))}</code></p>",
    ]
    for scenario_id, scenario_payload in summary["scenarios"].items():
        parts.append(f"<h2>Scenario <code>{escape(scenario_id)}</code></h2>")
        parts.append("<table border='1'>")
        parts.append(
            "<tr><th>workload</th><th>best_profile</th><th>latency_ms</th>"
            "<th>quality_score</th><th>speedup_vs_baseline</th></tr>"
        )
        for workload_id, workload_summary in scenario_payload["workloads"].items():
            best = workload_summary["best_profile"]
            parts.append(
                "<tr>"
                f"<td>{escape(workload_id)}</td>"
                f"<td>{escape(str(best.get('profile_id', '')))}</td>"
                f"<td>{escape(str(best.get('latency_ms', '')))}</td>"
                f"<td>{escape(str(best.get('quality_score', '')))}</td>"
                f"<td>{escape(str(workload_summary.get('best_speedup_vs_baseline', '')))}</td>"
                "</tr>"
            )
        parts.append("</table>")
    parts.append("</body></html>")
    return "\n".join(parts) + "\n"
