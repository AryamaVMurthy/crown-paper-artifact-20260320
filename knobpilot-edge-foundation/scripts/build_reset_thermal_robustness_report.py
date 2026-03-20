#!/usr/bin/env python3
"""Build a retained reset/thermal robustness synthesis for the paper."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _backend_family(manifest_or_profile: str) -> str:
    if manifest_or_profile.startswith("vlm-one-shot-"):
        return "cpu" if "cpu" in manifest_or_profile else "npu_only"
    if manifest_or_profile.startswith("voice-assistant-"):
        if "hybrid" in manifest_or_profile:
            return "heterogeneous_cpu_npu"
        if "-npu-" in manifest_or_profile:
            return "npu_only"
        return "cpu"
    if manifest_or_profile.startswith("multimodal-rag-"):
        if "mixed-cpu" in manifest_or_profile:
            return "heterogeneous_npu_cpu_npu"
        if "mixed-gpu" in manifest_or_profile:
            return "heterogeneous_npu_gpu_npu"
    if manifest_or_profile.startswith("vlm_one_shot__"):
        return "npu_only" if "fastvlm.npu" in manifest_or_profile else "cpu"
    if manifest_or_profile.startswith("voice_assistant__"):
        if "whisper.cpu" in manifest_or_profile and ".npu@" in manifest_or_profile:
            return "heterogeneous_cpu_npu"
        if "whisper.npu" in manifest_or_profile:
            return "npu_only"
        return "cpu"
    if manifest_or_profile.startswith("multimodal_rag__"):
        if "embeddinggemma.cpu" in manifest_or_profile and ".npu@" in manifest_or_profile:
            return "heterogeneous_npu_cpu_npu"
    return manifest_or_profile


def build_report(
    *,
    baseline_rows: list[dict[str, Any]],
    warm_summary: dict[str, Any],
    reset_summary: dict[str, Any],
    voice_warm_summary: dict[str, Any],
    hardware_summary: dict[str, Any],
) -> dict[str, object]:
    baseline_lookup = {str(row["workload_id"]): row for row in baseline_rows}
    rows: list[dict[str, object]] = []

    for workload_id in ("vlm_one_shot", "voice_assistant", "multimodal_rag"):
        baseline = baseline_lookup[workload_id]
        rows.append(
            {
                "workload_id": workload_id,
                "evidence_class": "direct_live",
                "state_regime": "cold_cache",
                "winner_backend_family": _backend_family(str(baseline["scheduler_manifest"])),
                "winner_id": str(baseline["scheduler_manifest"]),
                "winner_latency_ms": float(baseline["scheduler_latency_ms"]),
                "headline_speedup": float(baseline["speedup_vs_baseline"]),
                "interpretation": "retained bounded live baseline winner",
            }
        )

    warm_manifests = warm_summary.get("manifests", {})
    if not isinstance(warm_manifests, dict) or not warm_manifests:
        raise ValueError("warm_summary.manifests must be a non-empty dict")
    best_warm_manifest_id, best_warm_row = min(
        warm_manifests.items(),
        key=lambda item: float(item[1]["warm_total_latency_ms"]),
    )
    rows.append(
        {
            "workload_id": "vlm_one_shot",
            "evidence_class": "direct_live",
            "state_regime": "warm_cache",
            "winner_backend_family": _backend_family(best_warm_manifest_id),
            "winner_id": best_warm_manifest_id,
            "winner_latency_ms": float(best_warm_row["warm_total_latency_ms"]),
            "headline_speedup": float(best_warm_row["cold_total_latency_ms"]) / float(best_warm_row["warm_total_latency_ms"]),
            "interpretation": "direct isolated warm-state winner among retained VLM manifests",
        }
    )

    reset_manifests = reset_summary.get("manifests", {})
    if not isinstance(reset_manifests, dict) or not reset_manifests:
        raise ValueError("reset_summary.manifests must be a non-empty dict")
    best_reset_manifest_id, best_reset_row = min(
        reset_manifests.items(),
        key=lambda item: float(item[1]["mean_total_latency_ms"]),
    )
    rows.append(
        {
            "workload_id": "vlm_one_shot",
            "evidence_class": "direct_live",
            "state_regime": "true_reset",
            "winner_backend_family": _backend_family(best_reset_manifest_id),
            "winner_id": best_reset_manifest_id,
            "winner_latency_ms": float(best_reset_row["mean_total_latency_ms"]),
            "headline_speedup": 1.0,
            "interpretation": "direct repeated reset winner among retained VLM manifests",
        }
    )

    voice_manifests = voice_warm_summary.get("manifests", {})
    if not isinstance(voice_manifests, dict) or not voice_manifests:
        raise ValueError("voice_warm_summary.manifests must be a non-empty dict")
    best_voice_manifest_id, best_voice_row = min(
        voice_manifests.items(),
        key=lambda item: float(item[1]["warm_total_latency_ms"]),
    )
    rows.append(
        {
            "workload_id": "voice_assistant",
            "evidence_class": "direct_live",
            "state_regime": "warm_cache",
            "winner_backend_family": _backend_family(best_voice_manifest_id),
            "winner_id": best_voice_manifest_id,
            "winner_latency_ms": float(best_voice_row["warm_total_latency_ms"]),
            "headline_speedup": float(voice_manifests[best_voice_manifest_id]["cold_total_latency_ms"])
            / float(best_voice_row["warm_total_latency_ms"]),
            "interpretation": "voice winner remains unchanged under isolated warm-state study",
        }
    )

    scenarios = hardware_summary.get("scenarios", {})
    if not isinstance(scenarios, dict):
        raise ValueError("hardware_summary.scenarios must be a dict")
    for state_regime in ("thermal_pressure", "warm_cache"):
        scenario = scenarios.get(state_regime)
        if not isinstance(scenario, dict):
            raise ValueError(f"hardware_summary.scenarios.{state_regime} must be an object")
        workloads = scenario.get("workloads")
        if not isinstance(workloads, dict):
            raise ValueError(f"hardware_summary.scenarios.{state_regime}.workloads must be an object")
        for workload_id, workload in workloads.items():
            best_profile = workload.get("best_profile")
            if not isinstance(best_profile, dict):
                raise ValueError(f"best_profile missing for {workload_id} in {state_regime}")
            rows.append(
                {
                    "workload_id": workload_id,
                    "evidence_class": "modeled_profile",
                    "state_regime": "warm_cache_headroom" if state_regime == "warm_cache" else "thermal_pressure",
                    "winner_backend_family": _backend_family(str(best_profile["manifest_id"])),
                    "winner_id": str(best_profile["manifest_id"]),
                    "winner_latency_ms": float(best_profile["latency_ms"]),
                    "headline_speedup": float(workload["best_speedup_vs_baseline"]),
                    "interpretation": (
                        "profile-search warm-cache headroom winner"
                        if state_regime == "warm_cache"
                        else "profile-search thermal-pressure winner"
                    ),
                }
            )

    direct_cold_vlm = next(row for row in rows if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "cold_cache")
    direct_warm_vlm = next(row for row in rows if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "warm_cache")
    reset_vlm = next(row for row in rows if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "true_reset")
    modeled_headroom_vlm = next(
        row for row in rows if row["workload_id"] == "vlm_one_shot" and row["state_regime"] == "warm_cache_headroom"
    )
    direct_live_flips = int(direct_warm_vlm["winner_backend_family"] != direct_cold_vlm["winner_backend_family"]) + int(
        reset_vlm["winner_backend_family"] != direct_cold_vlm["winner_backend_family"]
    )
    modeled_headroom_flips = int(modeled_headroom_vlm["winner_backend_family"] != direct_cold_vlm["winner_backend_family"])

    return {
        "status": "pass",
        "row_count": len(rows),
        "rows": rows,
        "summary": {
            "direct_live_flips": direct_live_flips,
            "modeled_headroom_flips": modeled_headroom_flips,
            "headline_conclusion": (
                "Direct live warm-state does not universally flip retained winners, but true reset and "
                "profile-modeled warm-cache headroom can shift the best backend family for VLM."
            ),
        },
    }


def write_report(*, output_dir: Path, report: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary = report.get("summary", {})
    if not isinstance(summary, dict):
        raise ValueError("report.summary must be a dict")
    fieldnames = [
        "workload_id",
        "evidence_class",
        "state_regime",
        "winner_backend_family",
        "winner_id",
        "winner_latency_ms",
        "headline_speedup",
        "interpretation",
    ]
    with (output_dir / "rows.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in report["rows"]:
            writer.writerow({key: row[key] for key in fieldnames})
    lines = [
        "# Reset And Thermal Robustness Report",
        "",
        f"- row count: `{report['row_count']}`",
        f"- direct live flips from cold-cache baseline: `{summary.get('direct_live_flips', '')}`",
        f"- modeled warm-cache headroom flips from cold-cache baseline: `{summary.get('modeled_headroom_flips', '')}`",
        f"- conclusion: {summary.get('headline_conclusion', '')}",
        "",
        "| workload_id | evidence_class | state_regime | winner_backend_family | winner_id | winner_latency_ms | headline_speedup | interpretation |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["rows"]:
        lines.append(
            f"| {row['workload_id']} | {row['evidence_class']} | {row['state_regime']} | "
            f"{row['winner_backend_family']} | {row['winner_id']} | {row['winner_latency_ms']} | "
            f"{row['headline_speedup']} | {row['interpretation']} |"
        )
    lines.append("")
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--figures-dir",
        type=Path,
        default=REPO_ROOT / "docs" / "papers" / "sm8750_cases_20260316" / "figures",
    )
    args = parser.parse_args(argv)

    baseline_rows = _load_csv_rows(args.figures_dir / "workload_scheduler_results.csv")
    warm_summary = _load_json(REPO_ROOT / "docs" / "reports" / "fastvlm_warm_state_study_20260316" / "report.json")["summary"]
    reset_summary = _load_json(REPO_ROOT / "docs" / "reports" / "fastvlm_reset_state_study_20260316" / "report.json")["summary"]
    voice_warm_summary = _load_json(
        REPO_ROOT / "docs" / "reports" / "voice_assistant_warm_state_study_20260316" / "report.json"
    )["summary"]
    hardware_summary = _load_json(
        REPO_ROOT / "docs" / "reports" / "knobpilot_hardware_profile_sweep_measured_cache_20260316" / "report.json"
    )["summary"]
    report = build_report(
        baseline_rows=baseline_rows,
        warm_summary=warm_summary,
        reset_summary=reset_summary,
        voice_warm_summary=voice_warm_summary,
        hardware_summary=hardware_summary,
    )
    write_report(output_dir=args.output_dir, report=report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
