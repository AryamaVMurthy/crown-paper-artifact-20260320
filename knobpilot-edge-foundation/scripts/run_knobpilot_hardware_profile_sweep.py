#!/usr/bin/env python3
"""Run the simulator-backed KnobPilot hardware profile sweep."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.hardware_profile_sweep import (
    build_default_hardware_profiles,
    iter_hardware_profile_sweep_rows,
    write_hardware_profile_report_streaming,
)
from eval.ingest import build_repo_measured_context
from eval.knob_sweep import (
    build_default_runtime_states,
    build_exhaustive_workload_manifests,
    run_knob_sweep,
)
from scheduler.planner import SupportAwareScheduler
from simulator.model import HybridSimulator
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


def _load_measured_cpu_thread_speedups(report_path: Path | None) -> dict[int, float]:
    if report_path is None:
        return {1: 1.0}
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    rows = payload.get("rows", [])
    summary = payload.get("summary", {})
    baseline_thread_count = int(summary.get("baseline_thread_count", 1))
    baseline_latency = float(summary.get("baseline_latency_ms", 0.0))
    speedups: dict[int, float] = {baseline_thread_count: 1.0}
    if baseline_latency <= 0.0:
        return speedups
    for row in rows:
        thread_count = int(row["thread_count"])
        latency_ms = float(row["latency_ms"])
        speedups[thread_count] = baseline_latency / latency_ms
    return speedups


def _load_measured_npu_mode_speedups(report_path: Path | None) -> dict[str, float]:
    if report_path is None:
        return {}
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    rows = payload.get("rows", [])
    summary = payload.get("summary", {})
    baseline_mode = str(summary.get("baseline_mode", "burst"))
    baseline_latency = float(summary.get("baseline_latency_ms", 0.0))
    speedups: dict[str, float] = {baseline_mode: 1.0}
    if baseline_latency <= 0.0:
        return speedups
    for row in rows:
        mode = str(row["mode"])
        latency_ms = float(row["latency_ms"])
        speedups[mode] = baseline_latency / latency_ms
    return speedups


def _load_measured_npu_vtcm_speedups(report_path: Path | None) -> dict[int, float]:
    if report_path is None:
        return {}
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    rows = payload.get("rows", [])
    summary = payload.get("summary", {})
    baseline_vtcm_size_mb = int(summary.get("baseline_vtcm_size_mb", 0))
    baseline_latency = float(summary.get("baseline_latency_ms", 0.0))
    speedups: dict[int, float] = {baseline_vtcm_size_mb: 1.0}
    if baseline_latency <= 0.0:
        return speedups
    for row in rows:
        vtcm_size_mb = int(row["vtcm_size_mb"])
        latency_ms = float(row["latency_ms"])
        speedups[vtcm_size_mb] = baseline_latency / latency_ms
    return speedups


def _load_measured_npu_hvx_speedups(report_path: Path | None) -> dict[int, float]:
    if report_path is None:
        return {}
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    rows = payload.get("rows", [])
    summary = payload.get("summary", {})
    baseline_num_hvx_threads = int(summary.get("baseline_num_hvx_threads", 0))
    baseline_latency = float(summary.get("baseline_latency_ms", 0.0))
    speedups: dict[int, float] = {baseline_num_hvx_threads: 1.0}
    if baseline_latency <= 0.0:
        return speedups
    for row in rows:
        num_hvx_threads = int(row["num_hvx_threads"])
        latency_ms = float(row["latency_ms"])
        speedups[num_hvx_threads] = baseline_latency / latency_ms
    return speedups


def _load_measured_cache_speedups(report_path: Path | None) -> dict[str, float]:
    if report_path is None:
        return {}
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    rows = payload.get("rows", [])
    summary = payload.get("summary", {})
    baseline_cache_state = str(summary.get("baseline_cache_state", "nocache"))
    baseline_latency = float(summary.get("baseline_latency_ms", 0.0))
    speedups: dict[str, float] = {baseline_cache_state: 1.0}
    if baseline_latency <= 0.0:
        return speedups
    for row in rows:
        cache_state = str(row["cache_state"])
        latency_ms = float(row["latency_ms"])
        speedups[cache_state] = baseline_latency / latency_ms
    return speedups


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--cpu-thread-sweep-report")
    parser.add_argument("--npu-htp-sweep-report")
    parser.add_argument("--npu-vtcm-sweep-report")
    parser.add_argument("--npu-hvx-sweep-report")
    parser.add_argument("--cpu-cache-sweep-report")
    parser.add_argument("--npu-cache-sweep-report")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    measured_cpu_speedups = _load_measured_cpu_thread_speedups(
        None if args.cpu_thread_sweep_report is None else Path(args.cpu_thread_sweep_report)
    )
    measured_npu_speedups = _load_measured_npu_mode_speedups(
        None if args.npu_htp_sweep_report is None else Path(args.npu_htp_sweep_report)
    )
    measured_npu_vtcm_speedups = _load_measured_npu_vtcm_speedups(
        None if args.npu_vtcm_sweep_report is None else Path(args.npu_vtcm_sweep_report)
    )
    measured_npu_hvx_speedups = _load_measured_npu_hvx_speedups(
        None if args.npu_hvx_sweep_report is None else Path(args.npu_hvx_sweep_report)
    )
    measured_cpu_cache_speedups = _load_measured_cache_speedups(
        None if args.cpu_cache_sweep_report is None else Path(args.cpu_cache_sweep_report)
    )
    measured_npu_cache_speedups = _load_measured_cache_speedups(
        None if args.npu_cache_sweep_report is None else Path(args.npu_cache_sweep_report)
    )

    registry = build_default_registry()
    catalog = build_default_catalog(registry)
    measured_context = build_repo_measured_context(REPO_ROOT)
    simulator = HybridSimulator()
    simulator.fit(measured_context.calibration_samples)
    scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)
    manifests_by_workload = build_exhaustive_workload_manifests(registry=registry, catalog=catalog)
    base_rows = run_knob_sweep(
        manifests_by_workload=manifests_by_workload,
        runtime_states=build_default_runtime_states(),
        registry=registry,
        catalog=catalog,
        scheduler=scheduler,
    )
    profiles = build_default_hardware_profiles(
        measured_cpu_thread_speedups=measured_cpu_speedups,
        measured_npu_mode_speedups=measured_npu_speedups,
        measured_npu_vtcm_speedups=measured_npu_vtcm_speedups,
        measured_cpu_cache_speedups=measured_cpu_cache_speedups,
        measured_npu_cache_speedups=measured_npu_cache_speedups,
        measured_npu_hvx_speedups=measured_npu_hvx_speedups,
    )
    rows = iter_hardware_profile_sweep_rows(base_rows=base_rows, profiles=profiles)
    write_hardware_profile_report_streaming(output_dir, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
