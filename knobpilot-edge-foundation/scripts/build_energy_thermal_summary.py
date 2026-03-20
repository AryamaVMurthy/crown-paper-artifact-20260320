#!/usr/bin/env python3
"""Summarize measured energy and power rows exposed by checked-in live reports."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

DEFAULT_LIVE_DEVICE_REPORT = (
    REPO_ROOT / "docs" / "reports" / "knobpilot_end_to_end_live_20260316_refresh" / "live_device" / "report.json"
)
DEFAULT_STREAM_REPORT = REPO_ROOT / "docs" / "reports" / "live_scheduler_streams_20260316_refresh" / "report.json"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-device-report", type=Path, default=DEFAULT_LIVE_DEVICE_REPORT)
    parser.add_argument("--stream-report", type=Path, default=DEFAULT_STREAM_REPORT)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args(argv)


def _load_json(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing energy summary source report: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Energy summary source report must be a JSON object: {path}")
    return payload


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def _energy_fields(metadata: dict[str, Any]) -> tuple[bool, float | None, float | None]:
    available = bool(metadata.get("energy_available"))
    energy_mj = metadata.get("energy_mj")
    mean_power_mw = metadata.get("mean_power_mw")
    if not available or energy_mj is None or mean_power_mw is None:
        return False, None, None
    energy = float(energy_mj)
    power = float(mean_power_mw)
    if energy < 0.0 or power < 0.0:
        raise ValueError("Energy summary encountered negative energy/power values")
    if energy == 0.0 and power == 0.0:
        return False, None, None
    return True, round(energy, 6), round(power, 6)


def build_summary(*, live_device_report_path: Path, stream_report_path: Path) -> dict[str, Any]:
    live_payload = _load_json(live_device_report_path)
    stream_payload = _load_json(stream_report_path)
    rows: list[dict[str, Any]] = []

    workload_row_count = 0
    stage_probe_row_count = 0
    stream_row_count = 0

    for workload in live_payload.get("workloads", []):
        if not isinstance(workload, dict):
            continue
        metadata = workload.get("metadata", {})
        if not isinstance(metadata, dict):
            continue
        available, energy_mj, mean_power_mw = _energy_fields(metadata)
        if not available:
            continue
        rows.append(
            {
                "scope": "workload",
                "workload_id": str(workload.get("workload_id")),
                "manifest_id": str(workload.get("manifest_id")),
                "latency_ms": round(float(workload["total_latency_ms"]), 6),
                "energy_mj": energy_mj,
                "mean_power_mw": mean_power_mw,
                "coverage": "full_workload",
                "policy_id": None,
                "step_id": None,
                "source_report": _display_path(live_device_report_path),
            }
        )
        workload_row_count += 1

    for probe in live_payload.get("stage_probes", []):
        if not isinstance(probe, dict):
            continue
        metadata = probe.get("metadata", {})
        if not isinstance(metadata, dict):
            continue
        available, energy_mj, mean_power_mw = _energy_fields(metadata)
        if not available:
            continue
        rows.append(
            {
                "scope": "stage_probe",
                "workload_id": None,
                "manifest_id": None,
                "stage_id": str(probe.get("stage_id")),
                "backend": str(probe.get("backend")),
                "latency_ms": round(float(probe["latency_ms"]), 6),
                "energy_mj": energy_mj,
                "mean_power_mw": mean_power_mw,
                "coverage": "single_stage_probe",
                "policy_id": None,
                "step_id": None,
                "source_report": _display_path(live_device_report_path),
            }
        )
        stage_probe_row_count += 1

    for policy in stream_payload.get("policies", []):
        if not isinstance(policy, dict) or policy.get("status") != "pass":
            continue
        policy_id = str(policy.get("policy_id"))
        for step in policy.get("steps", []):
            if not isinstance(step, dict):
                continue
            metadata = step
            available, energy_mj, mean_power_mw = _energy_fields(metadata)
            if not available:
                continue
            rows.append(
                {
                    "scope": "stream_step",
                    "workload_id": str(step.get("workload_id")),
                    "manifest_id": str(step.get("selected_manifest_id")),
                    "latency_ms": round(float(step["measured_latency_ms"]), 6),
                    "energy_mj": energy_mj,
                    "mean_power_mw": mean_power_mw,
                    "coverage": "selected_stream_step",
                    "policy_id": policy_id,
                    "step_id": str(step.get("step_id")),
                    "source_report": _display_path(stream_report_path),
                }
            )
            stream_row_count += 1

    rows.sort(key=lambda row: (row["scope"], str(row.get("workload_id")), str(row.get("step_id")), str(row.get("stage_id"))))
    return {
        "status": "pass",
        "thermal_available": False,
        "measurement_mode": "battery_current_voltage_only",
        "coverage_note": (
            "The checked-in artifact exposes battery-backed energy/power only on a subset of workload, stream-step, "
            "and stage-probe runs. No comparable thermal-zone traces are emitted by the retained reports."
        ),
        "workload_row_count": workload_row_count,
        "stream_row_count": stream_row_count,
        "stage_probe_row_count": stage_probe_row_count,
        "total_row_count": len(rows),
        "rows": rows,
    }


def _report_lines(summary: dict[str, Any]) -> list[str]:
    lines = [
        "# Energy and Power Summary",
        "",
        f"- measurement mode: `{summary['measurement_mode']}`",
        f"- thermal available: `{summary['thermal_available']}`",
        f"- workload rows: `{summary['workload_row_count']}`",
        f"- stream-step rows: `{summary['stream_row_count']}`",
        f"- stage-probe rows: `{summary['stage_probe_row_count']}`",
        "",
        summary["coverage_note"],
        "",
        "| scope | workload / stage | manifest / policy | latency ms | energy mJ | mean power mW | coverage |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for row in summary["rows"]:
        if row["scope"] == "stage_probe":
            name = f"{row['stage_id']} ({row['backend']})"
            manifest = "stage probe"
        elif row["scope"] == "stream_step":
            name = f"{row['workload_id']} / {row['step_id']}"
            manifest = f"{row['policy_id']} / {row['manifest_id']}"
        else:
            name = str(row["workload_id"])
            manifest = str(row["manifest_id"])
        lines.append(
            f"| {row['scope']} | {name} | {manifest} | {row['latency_ms']} | {row['energy_mj']} | {row['mean_power_mw']} | {row['coverage']} |"
        )
    return lines


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    summary = build_summary(
        live_device_report_path=args.live_device_report,
        stream_report_path=args.stream_report,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (args.output_dir / "report.md").write_text(
        "\n".join(_report_lines(summary)) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
