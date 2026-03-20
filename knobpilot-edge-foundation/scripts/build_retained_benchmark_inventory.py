#!/usr/bin/env python3
"""Build a broader retained benchmark inventory from verified report artifacts."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from statistics import mean


def _quantile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((len(ordered) - 1) * q))))
    return float(ordered[idx])


def _parse_status_md(path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    pattern = re.compile(r"^- ([^:]+): `(.*)`$")
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line.strip())
        if match:
            result[match.group(1)] = match.group(2)
    return result


def _load_cache_preload_inventory(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_gqa_summary(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload.get("rows", [])
    latencies = [float(row["latency_ms"]) for row in rows]
    correct_count = sum(1 for row in rows if bool(row.get("correct", False)))
    row_count = len(rows)
    return {
        "row_count": row_count,
        "correct_count": correct_count,
        "accuracy": (correct_count / row_count) if row_count else 0.0,
        "mean_latency_ms": mean(latencies) if latencies else 0.0,
        "p50_latency_ms": _quantile(latencies, 0.50),
        "p95_latency_ms": _quantile(latencies, 0.95),
        "report_path": str(path),
    }


def _load_warm_summary(path: Path, *, label: str) -> dict[str, object]:
    summary = json.loads(path.read_text(encoding="utf-8"))["summary"]
    manifests = summary.get("manifests", {})
    best_manifest_id = summary.get("best_warm_manifest_id")
    best_manifest = manifests.get(best_manifest_id, {}) if best_manifest_id is not None else {}
    return {
        "label": label,
        "status": summary.get("status"),
        "best_warm_manifest_id": best_manifest_id,
        "best_warm_speedup": best_manifest.get("warm_total_speedup"),
        "manifest_count": summary.get("manifest_count"),
        "report_path": str(path),
    }


def _load_reset_summary(path: Path) -> dict[str, object]:
    summary = json.loads(path.read_text(encoding="utf-8"))["summary"]
    manifests = summary.get("manifests", {})
    best_manifest_id = summary.get("best_reset_manifest_id")
    best_manifest = manifests.get(best_manifest_id, {}) if best_manifest_id is not None else {}
    return {
        "status": summary.get("status"),
        "best_reset_manifest_id": best_manifest_id,
        "best_reset_mean_latency_ms": best_manifest.get("mean_total_latency_ms"),
        "manifest_count": summary.get("manifest_count"),
        "repeat_count": summary.get("repeat_count"),
        "report_path": str(path),
    }


def _load_scheduler_summary(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    policies = payload.get("policies", [])
    return {
        "status": payload.get("status"),
        "policy_count": len(policies),
        "failing_policy_count": payload.get("failing_policy_count"),
        "policies": [
            {
                "policy_id": policy.get("policy_id"),
                "status": policy.get("status"),
                "step_count": policy.get("step_count"),
                "total_latency_ms": policy.get("total_latency_ms"),
                "total_regret_ms": policy.get("total_regret_ms"),
            }
            for policy in policies
        ],
        "report_path": str(path),
    }


def _load_hardware_summary(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    scenarios = payload.get("scenarios", {})
    flat_rows: list[dict[str, object]] = []
    for scenario_id, scenario in sorted(scenarios.items()):
        for workload_id, workload in sorted(scenario.get("workloads", {}).items()):
            flat_rows.append(
                {
                    "scenario_id": scenario_id,
                    "workload_id": workload_id,
                    "best_speedup_vs_baseline": workload.get("best_speedup_vs_baseline"),
                    "best_profile_id": workload.get("best_profile", {}).get("profile_id"),
                    "best_manifest_id": workload.get("best_profile", {}).get("manifest_id"),
                }
            )
    return {
        "scenario_count": len(scenarios),
        "rows": flat_rows,
        "report_path": str(path),
    }


def _load_measured_acceptance(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        "overall_status": payload.get("overall_status"),
        "pass_count": payload.get("pass_count"),
        "fail_count": payload.get("fail_count"),
        "scope": payload.get("scope"),
        "report_path": str(path),
    }


def _load_simulator_verification(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        "latency_mape": payload.get("latency_mape"),
        "memory_mape": payload.get("memory_mape"),
        "sample_count": payload.get("sample_count"),
        "scenario_count": len(payload.get("robustness_scenarios", [])),
        "report_path": str(path),
    }


def _load_workload_comparisons(path: Path) -> dict[str, object]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    return {
        "row_count": len(rows),
        "rows": [
            {
                "workload_id": row.get("workload_id"),
                "latency_speedup": row.get("latency_speedup"),
                "candidate_label": row.get("candidate_label"),
            }
            for row in rows
        ],
        "report_path": str(path),
    }


def write_inventory(output_dir: Path, payload: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Retained Benchmark Inventory",
        "",
        "## Status Snapshots",
        "",
        f"- live acceptance: `{payload['status_snapshots']['live'].get('acceptance status', 'unknown')}`",
        f"- live device status: `{payload['status_snapshots']['live'].get('live device status', 'unknown')}`",
        f"- holdout acceptance: `{payload['status_snapshots']['holdout'].get('acceptance status', 'unknown')}`",
        f"- holdout device status: `{payload['status_snapshots']['holdout'].get('live device holdout status', 'unknown')}`",
        "",
        "## Cache And Preload",
        "",
        f"- cache run count: `{len(payload['cache_preload']['cache_runs'])}`",
        f"- preload row count: `{len(payload['cache_preload']['preload_modes'])}`",
        "",
        "## GQA",
        "",
        f"- row count: `{payload['gqa']['row_count']}`",
        f"- accuracy: `{payload['gqa']['accuracy']:.6f}`",
        f"- mean latency ms: `{payload['gqa']['mean_latency_ms']:.6f}`",
        f"- p50 latency ms: `{payload['gqa']['p50_latency_ms']:.6f}`",
        f"- p95 latency ms: `{payload['gqa']['p95_latency_ms']:.6f}`",
        "",
        "## Measured Bundle",
        "",
        f"- acceptance: `{payload['measured_bundle']['overall_status']}`",
        f"- pass count: `{payload['measured_bundle']['pass_count']}`",
        f"- fail count: `{payload['measured_bundle']['fail_count']}`",
        f"- simulator latency MAPE: `{payload['simulator']['latency_mape']}`",
        f"- simulator memory MAPE: `{payload['simulator']['memory_mape']}`",
        f"- simulator sample count: `{payload['simulator']['sample_count']}`",
        f"- workload comparison rows: `{payload['workload_comparisons']['row_count']}`",
        "",
        "## Warm And Reset",
        "",
        f"- FastVLM warm best: `{payload['fastvlm_warm']['best_warm_manifest_id']}` speedup=`{payload['fastvlm_warm']['best_warm_speedup']}`",
        f"- Voice warm best: `{payload['voice_warm']['best_warm_manifest_id']}` speedup=`{payload['voice_warm']['best_warm_speedup']}`",
        f"- FastVLM reset best: `{payload['fastvlm_reset']['best_reset_manifest_id']}` mean_latency_ms=`{payload['fastvlm_reset']['best_reset_mean_latency_ms']}`",
        "",
        "## Scheduler Policies",
        "",
    ]
    for row in payload["scheduler"]["policies"]:
        lines.append(
            f"- `{row['policy_id']}` status=`{row['status']}` steps=`{row['step_count']}` "
            f"latency_ms=`{row['total_latency_ms']}` regret_ms=`{row['total_regret_ms']}`"
        )
    lines.extend(["", "## Hardware Profiles", ""])
    for row in payload["hardware"]["rows"]:
        lines.append(
            f"- scenario=`{row['scenario_id']}` workload=`{row['workload_id']}` "
            f"best_speedup_vs_baseline=`{row['best_speedup_vs_baseline']}` "
            f"profile=`{row['best_profile_id']}`"
        )
    lines.extend(["", "## Workload Comparisons", ""])
    for row in payload["workload_comparisons"]["rows"]:
        lines.append(
            f"- workload=`{row['workload_id']}` latency_speedup=`{row['latency_speedup']}` "
            f"candidate=`{row['candidate_label']}`"
        )
    (output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cache-preload-inventory", type=Path, required=True)
    parser.add_argument("--gqa-report", type=Path, required=True)
    parser.add_argument("--fastvlm-warm-report", type=Path, required=True)
    parser.add_argument("--voice-warm-report", type=Path, required=True)
    parser.add_argument("--fastvlm-reset-report", type=Path, required=True)
    parser.add_argument("--scheduler-report", type=Path, required=True)
    parser.add_argument("--hardware-summary", type=Path, required=True)
    parser.add_argument("--measured-acceptance-report", type=Path, required=True)
    parser.add_argument("--simulator-verification-report", type=Path, required=True)
    parser.add_argument("--workload-comparisons-report", type=Path, required=True)
    parser.add_argument("--live-status-md", type=Path, required=True)
    parser.add_argument("--holdout-status-md", type=Path, required=True)
    args = parser.parse_args(argv)

    payload = {
        "cache_preload": _load_cache_preload_inventory(args.cache_preload_inventory),
        "gqa": _load_gqa_summary(args.gqa_report),
        "fastvlm_warm": _load_warm_summary(args.fastvlm_warm_report, label="fastvlm"),
        "voice_warm": _load_warm_summary(args.voice_warm_report, label="voice"),
        "fastvlm_reset": _load_reset_summary(args.fastvlm_reset_report),
        "scheduler": _load_scheduler_summary(args.scheduler_report),
        "hardware": _load_hardware_summary(args.hardware_summary),
        "measured_bundle": _load_measured_acceptance(args.measured_acceptance_report),
        "simulator": _load_simulator_verification(args.simulator_verification_report),
        "workload_comparisons": _load_workload_comparisons(args.workload_comparisons_report),
        "status_snapshots": {
            "live": _parse_status_md(args.live_status_md),
            "holdout": _parse_status_md(args.holdout_status_md),
        },
    }
    write_inventory(args.output_dir, payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
