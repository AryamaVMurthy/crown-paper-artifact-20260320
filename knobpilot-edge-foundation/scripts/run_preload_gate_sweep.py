#!/usr/bin/env python3
"""Search lease-gated preload thresholds against recorded replay traces."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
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


def _parse_csv_values(raw: str, *, cast) -> list[Any]:
    values = [item.strip() for item in raw.split(",") if item.strip()]
    if not values:
        raise ValueError("value list must be non-empty")
    return [cast(item) for item in values]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-report", action="append", required=True, type=Path)
    parser.add_argument("--policy-id", action="append", required=True)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--group-by-policy-id",
        action="store_true",
        help="Tune one lease-gate config per policy id and aggregate the replay result.",
    )
    parser.add_argument("--queue-depth-values", default="1,2", help="Comma-separated integer grid")
    parser.add_argument("--thermal-headroom-values", default="0.0,0.55,0.7", help="Comma-separated float grid")
    parser.add_argument("--net-benefit-values", default="0,250,500,1000", help="Comma-separated float grid")
    parser.add_argument("--cost-threshold-values", default="0.5,1.0", help="Comma-separated float grid")
    parser.add_argument("--warm-value-values", default="0,500", help="Comma-separated float grid")
    return parser.parse_args(argv)


def _load_report(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Source report does not exist: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Source report must contain a JSON object: {path}")
    return payload


def _policy_map() -> dict[str, Any]:
    return {policy.policy_id: policy for policy in build_default_stream_policies()}


def _build_policy(policy_id: str, *, metadata: dict[str, Any]) -> Any:
    policies = _policy_map()
    if policy_id not in policies:
        raise ValueError(f"Unknown policy id: {policy_id!r}")
    return replace(policies[policy_id], metadata=metadata)


def _iter_configs(args: argparse.Namespace) -> list[dict[str, Any]]:
    queue_depth_values = _parse_csv_values(args.queue_depth_values, cast=int)
    thermal_headroom_values = _parse_csv_values(args.thermal_headroom_values, cast=float)
    net_benefit_values = _parse_csv_values(args.net_benefit_values, cast=float)
    cost_threshold_values = _parse_csv_values(args.cost_threshold_values, cast=float)
    warm_value_values = _parse_csv_values(args.warm_value_values, cast=float)
    configs: list[dict[str, Any]] = []
    for queue_depth in queue_depth_values:
        for thermal_headroom in thermal_headroom_values:
            for net_benefit in net_benefit_values:
                for cost_threshold in cost_threshold_values:
                    for warm_value in warm_value_values:
                        configs.append(
                            {
                                "preload_min_queue_depth": int(queue_depth),
                                "preload_min_thermal_headroom": float(thermal_headroom),
                                "preload_min_net_benefit_ms": float(net_benefit),
                                "preload_cost_threshold_ratio": float(cost_threshold),
                                "preload_min_warm_value_ms": float(warm_value),
                                "execute_preloads": True,
                            }
                        )
    return configs


def _evaluate_config_on_traces(
    *,
    trace_specs: list[tuple[dict[str, Any], str]],
    config: dict[str, Any],
) -> dict[str, Any]:
    total_baseline = 0.0
    total_counterfactual = 0.0
    suppressed_preload_count = 0
    per_trace: list[dict[str, Any]] = []
    for report, policy_id in trace_specs:
        policy = _build_policy(policy_id, metadata=dict(config))
        replay = replay_preload_gate_from_report_policy(
            report=report,
            policy=policy,
            scheduler=None,
            output_dir=None,
        )
        total_baseline += float(replay["baseline_total_latency_ms"])
        total_counterfactual += float(replay["counterfactual_total_latency_ms"])
        suppressed_preload_count += int(replay["suppressed_preload_count"])
        per_trace.append(
            {
                "policy_id": policy_id,
                "baseline_total_latency_ms": float(replay["baseline_total_latency_ms"]),
                "counterfactual_total_latency_ms": float(replay["counterfactual_total_latency_ms"]),
                "speedup_vs_baseline": float(replay["speedup_vs_baseline"] or 0.0),
                "suppressed_preload_count": int(replay["suppressed_preload_count"]),
            }
        )
    speedup = total_baseline / total_counterfactual if total_counterfactual > 0.0 else None
    return {
        "config": config,
        "total_baseline_latency_ms": round(total_baseline, 6),
        "total_counterfactual_latency_ms": round(total_counterfactual, 6),
        "speedup_vs_baseline": None if speedup is None else round(speedup, 6),
        "suppressed_preload_count": suppressed_preload_count,
        "per_trace": per_trace,
    }


def _pick_best_evaluation(evaluations: list[dict[str, Any]]) -> dict[str, Any]:
    if not evaluations:
        raise ValueError("No configurations were evaluated")
    best = evaluations[0]
    for evaluation in evaluations[1:]:
        best_speedup = float(best["speedup_vs_baseline"] or 0.0)
        current_speedup = float(evaluation["speedup_vs_baseline"] or 0.0)
        if current_speedup > best_speedup:
            best = evaluation
        elif current_speedup == best_speedup and evaluation["suppressed_preload_count"] > best["suppressed_preload_count"]:
            best = evaluation
    return best


def search_preload_gate_configs(
    *,
    source_reports: list[dict[str, Any]],
    policy_ids: list[str],
    configs: list[dict[str, Any]],
) -> dict[str, Any]:
    if len(source_reports) != len(policy_ids):
        raise ValueError("source_reports and policy_ids must have the same length")
    trace_specs = list(zip(source_reports, policy_ids, strict=True))
    if not trace_specs:
        raise ValueError("At least one trace is required")

    evaluations = [_evaluate_config_on_traces(trace_specs=trace_specs, config=config) for config in configs]
    best = _pick_best_evaluation(evaluations)
    return {
        "trace_count": len(trace_specs),
        "config_count": len(configs),
        "best": best,
        "evaluations": evaluations,
    }


def search_preload_gate_configs_by_policy_id(
    *,
    source_reports: list[dict[str, Any]],
    policy_ids: list[str],
    configs: list[dict[str, Any]],
) -> dict[str, Any]:
    if len(source_reports) != len(policy_ids):
        raise ValueError("source_reports and policy_ids must have the same length")
    trace_specs = list(zip(source_reports, policy_ids, strict=True))
    if not trace_specs:
        raise ValueError("At least one trace is required")

    grouped_specs: dict[str, list[tuple[dict[str, Any], str]]] = defaultdict(list)
    for report, policy_id in trace_specs:
        grouped_specs[policy_id].append((report, policy_id))

    best_by_policy_id: dict[str, dict[str, Any]] = {}
    for policy_id, group_specs in grouped_specs.items():
        group_evaluations = [_evaluate_config_on_traces(trace_specs=group_specs, config=config) for config in configs]
        best_by_policy_id[policy_id] = _pick_best_evaluation(group_evaluations)

    aggregate_per_trace: list[dict[str, Any]] = []
    total_baseline_latency_ms = 0.0
    total_counterfactual_latency_ms = 0.0
    total_suppressed_preload_count = 0
    for report, policy_id in trace_specs:
        best_config = best_by_policy_id[policy_id]["config"]
        replay = replay_preload_gate_from_report_policy(
            report=report,
            policy=_build_policy(policy_id, metadata=dict(best_config)),
            scheduler=None,
            output_dir=None,
        )
        total_baseline_latency_ms += float(replay["baseline_total_latency_ms"])
        total_counterfactual_latency_ms += float(replay["counterfactual_total_latency_ms"])
        total_suppressed_preload_count += int(replay["suppressed_preload_count"])
        aggregate_per_trace.append(
            {
                "policy_id": policy_id,
                "baseline_total_latency_ms": float(replay["baseline_total_latency_ms"]),
                "counterfactual_total_latency_ms": float(replay["counterfactual_total_latency_ms"]),
                "speedup_vs_baseline": float(replay["speedup_vs_baseline"] or 0.0),
                "suppressed_preload_count": int(replay["suppressed_preload_count"]),
            }
        )
    speedup = total_baseline_latency_ms / total_counterfactual_latency_ms if total_counterfactual_latency_ms > 0.0 else None
    best = {
        "config_by_policy_id": {policy_id: best_by_policy_id[policy_id]["config"] for policy_id in sorted(best_by_policy_id)},
        "total_baseline_latency_ms": round(total_baseline_latency_ms, 6),
        "total_counterfactual_latency_ms": round(total_counterfactual_latency_ms, 6),
        "speedup_vs_baseline": None if speedup is None else round(speedup, 6),
        "suppressed_preload_count": total_suppressed_preload_count,
        "per_trace": aggregate_per_trace,
    }
    return {
        "trace_count": len(trace_specs),
        "config_count": len(configs),
        "policy_group_count": len(grouped_specs),
        "best": best,
        "best_by_policy_id": best_by_policy_id,
    }


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if len(args.source_report) != len(args.policy_id):
        raise ValueError("Must provide one policy id per source report")
    reports = [_load_report(path) for path in args.source_report]
    configs = _iter_configs(args)
    if getattr(args, "group_by_policy_id", False):
        summary = search_preload_gate_configs_by_policy_id(
            source_reports=reports,
            policy_ids=list(args.policy_id),
            configs=configs,
        )
    else:
        summary = search_preload_gate_configs(
            source_reports=reports,
            policy_ids=list(args.policy_id),
            configs=configs,
        )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Preload Gate Sweep",
        "",
        f"- trace count: `{summary['trace_count']}`",
        f"- config count: `{summary['config_count']}`",
        f"- best speedup: `{summary['best']['speedup_vs_baseline']}`",
    ]
    if "config" in summary["best"]:
        lines.append(f"- best config: `{summary['best']['config']}`")
    else:
        lines.append(f"- policy-group count: `{summary.get('policy_group_count', 0)}`")
        lines.append(f"- best config by policy id: `{summary['best']['config_by_policy_id']}`")
    lines.extend([
        "",
        "| policy id | baseline ms | counterfactual ms | speedup | suppressed preloads |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for row in summary["best"]["per_trace"]:
        lines.append(
            f"| {row['policy_id']} | {row['baseline_total_latency_ms']} | {row['counterfactual_total_latency_ms']} | "
            f"{row['speedup_vs_baseline']} | {row['suppressed_preload_count']} |"
        )
    (args.output_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
