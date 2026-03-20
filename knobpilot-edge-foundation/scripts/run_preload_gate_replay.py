#!/usr/bin/env python3
"""Replay a preload-gated scheduler policy against a recorded report."""

from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.replay_scheduler_streams import replay_preload_gate_from_report_policy
from scripts.run_live_scheduler_streams import build_default_stream_policies


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-report", type=Path, required=True)
    parser.add_argument("--policy-id", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--preload-min-queue-depth", type=int, default=None)
    parser.add_argument("--preload-min-thermal-headroom", type=float, default=None)
    parser.add_argument("--preload-min-net-benefit-ms", type=float, default=None)
    parser.add_argument(
        "--no-queue-repeat-horizon",
        action="store_true",
        help="Disable future workload queue repetition when replaying the report.",
    )
    return parser.parse_args(argv)


def _load_report(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Source report does not exist: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Source report must contain a JSON object: {path}")
    return payload


def _build_policy(policy_id: str, args: argparse.Namespace) -> Any:
    policies = {policy.policy_id: policy for policy in build_default_stream_policies()}
    if policy_id not in policies:
        raise ValueError(f"Unknown policy id: {policy_id!r}")
    policy = policies[policy_id]
    metadata = dict(policy.metadata)
    if args.preload_min_queue_depth is not None:
        metadata["preload_min_queue_depth"] = int(args.preload_min_queue_depth)
    if args.preload_min_thermal_headroom is not None:
        metadata["preload_min_thermal_headroom"] = float(args.preload_min_thermal_headroom)
    if args.preload_min_net_benefit_ms is not None:
        metadata["preload_min_net_benefit_ms"] = float(args.preload_min_net_benefit_ms)
    return replace(policy, metadata=metadata)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report = _load_report(args.source_report)
    policy = _build_policy(args.policy_id, args)

    replay_report = replay_preload_gate_from_report_policy(
        report=report,
        policy=policy,
        output_dir=args.output_dir,
        include_queue_workload_ids=not args.no_queue_repeat_horizon,
    )

    summary = {
        "source_report": str(args.source_report),
        "policy_id": args.policy_id,
        "output_dir": str(args.output_dir),
        "status": replay_report["status"],
        "baseline_total_latency_ms": replay_report["baseline_total_latency_ms"],
        "counterfactual_total_latency_ms": replay_report["counterfactual_total_latency_ms"],
        "speedup_vs_baseline": replay_report["speedup_vs_baseline"],
        "suppressed_preload_count": replay_report["suppressed_preload_count"],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
