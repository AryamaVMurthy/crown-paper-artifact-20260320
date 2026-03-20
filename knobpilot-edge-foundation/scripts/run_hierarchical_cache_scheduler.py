#!/usr/bin/env python3
"""Run the hierarchical cache scheduler on either repeated Gemma1B service windows or bounded mixed streams."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.run_gemma1b_resident_window_scheduler import main as run_resident_window_main
from scripts.run_live_scheduler_streams import main as run_live_scheduler_streams_main


def _load_hierarchical_cache_scheduler_module():
    module_path = REPO_ROOT / "scheduler" / "hierarchical_cache_scheduler.py"
    spec = importlib.util.spec_from_file_location("hierarchical_cache_scheduler", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _write_decision_report(*, output_dir: Path, request, decision) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "request": {
            "workflow_kind": request.workflow_kind,
            "request_count": request.request_count,
            "repeated_stage_id": request.repeated_stage_id,
            "num_cpu_threads": request.num_cpu_threads,
        },
        "decision": {
            "scheduler_kind": decision.scheduler_kind,
            "recommended_policy": decision.recommended_policy,
            "predicted_speedup_vs_baseline": decision.predicted_speedup_vs_baseline,
            "rationale": decision.rationale,
            "recommendation": None
            if decision.recommendation is None
            else {
                "request_count": decision.recommendation.request_count,
                "num_cpu_threads": decision.recommendation.num_cpu_threads,
                "recommended_policy": decision.recommendation.recommended_policy,
                "recommended_speedup_vs_nocache": decision.recommendation.recommended_speedup_vs_nocache,
                "lease_action": decision.recommendation.lease_action,
                "lease_margin_ms": decision.recommendation.lease_margin_ms,
                "lease_horizon_requests": decision.recommendation.lease_horizon_requests,
                "reuse_horizon_requests": decision.recommendation.reuse_horizon_requests,
                "recommended_total_latency_ms": decision.recommendation.recommended_total_latency_ms,
                "nocache_total_latency_ms": decision.recommendation.nocache_total_latency_ms,
                "source_report_path": decision.recommendation.source_report_path,
            },
        },
    }
    (output_dir / "decision.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--workflow-kind",
        required=True,
        choices=("repeated_service_window", "mixed_stream"),
    )
    parser.add_argument("--request-count", type=int, default=8)
    parser.add_argument("--repeated-stage-id", default=None)
    parser.add_argument("--num-cpu-threads", type=int, default=None)
    parser.add_argument("--promotion-threshold", type=float, default=1.1)
    parser.add_argument("--mixed-scenario", default="default")
    parser.add_argument("--repeat-count", type=int, default=1)
    args = parser.parse_args(argv)

    scheduler_module = _load_hierarchical_cache_scheduler_module()
    scheduler = scheduler_module.HierarchicalCacheScheduler.from_repo_root(
        repo_root=REPO_ROOT,
        min_resident_window_speedup=args.promotion_threshold,
    )
    request = scheduler_module.HierarchicalSchedulingRequest(
        workflow_kind=args.workflow_kind,
        request_count=args.request_count,
        repeated_stage_id=args.repeated_stage_id,
        num_cpu_threads=args.num_cpu_threads,
    )
    decision = scheduler.choose(request)
    _write_decision_report(output_dir=args.output_dir, request=request, decision=decision)
    if decision.scheduler_kind == "resident_window":
        return run_resident_window_main(
            [
                "--output-dir",
                str(args.output_dir),
                "--request-count",
                str(args.request_count),
                "--num-cpu-threads",
                str(args.num_cpu_threads),
            ]
        )
    return run_live_scheduler_streams_main(
        [
            "--scenario",
            args.mixed_scenario,
            "--output-dir",
            str(args.output_dir),
            "--repeat-count",
            str(args.repeat_count),
        ]
    )


if __name__ == "__main__":
    raise SystemExit(main())
