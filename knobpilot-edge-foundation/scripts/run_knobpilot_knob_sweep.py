#!/usr/bin/env python3
"""Run the exhaustive KnobPilot knob sweep over the current measured bundle surface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.ingest import build_repo_measured_context
from eval.knob_sweep import (
    build_default_runtime_states,
    build_exhaustive_workload_manifests,
    run_knob_sweep,
    summarize_knob_sweep,
    write_knob_sweep_report,
)
from scheduler.planner import SupportAwareScheduler
from simulator.model import HybridSimulator
from stage.registry import build_default_registry
from variant_catalog.catalog import build_default_catalog


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    measured_context = build_repo_measured_context(REPO_ROOT)
    registry = build_default_registry()
    catalog = build_default_catalog(registry)
    simulator = HybridSimulator()
    simulator.fit(measured_context.calibration_samples)
    scheduler = SupportAwareScheduler(registry=registry, catalog=catalog, simulator=simulator)

    manifests_by_workload = build_exhaustive_workload_manifests(registry=registry, catalog=catalog)
    runtime_states = build_default_runtime_states()
    rows = run_knob_sweep(
        manifests_by_workload=manifests_by_workload,
        runtime_states=runtime_states,
        registry=registry,
        catalog=catalog,
        scheduler=scheduler,
    )
    summary = summarize_knob_sweep(rows)
    write_knob_sweep_report(output_dir=args.output_dir, summary=summary, rows=rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
