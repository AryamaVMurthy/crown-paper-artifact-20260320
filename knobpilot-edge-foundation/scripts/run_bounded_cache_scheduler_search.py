#!/usr/bin/env python3
"""Run a bounded fair live search over cache-aware scheduler families."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from eval.live_scheduler_streams import (
    _build_scheduler,
    run_rotating_isolated_live_scheduler_stream_holdout,
)
from scripts.run_live_scheduler_streams import build_policy_family, build_stream_requests


def _scenario_to_stream_name(scenario: str) -> str:
    if scenario == "mixed_default":
        return "default"
    return scenario


def _mean_latency(policy: dict[str, Any]) -> float:
    total = policy.get("total_latency_ms")
    if not isinstance(total, dict):
        return float("inf")
    return float(total["mean"])


def _choose_target_policy(policies: list[dict[str, Any]]) -> dict[str, Any]:
    preferred = next(
        (
            policy
            for policy in policies
            if str(policy.get("policy_id")) == "scheduler_support_cache_aware"
        ),
        None,
    )
    if preferred is not None:
        return preferred
    return min(policies, key=_mean_latency)


def _choose_strongest_baseline(policies: list[dict[str, Any]], *, target_policy_id: str) -> dict[str, Any]:
    baseline_candidates = [
        policy for policy in policies if str(policy.get("policy_id")) != target_policy_id
    ]
    if not baseline_candidates:
        raise ValueError("Need at least one baseline policy to summarize search result")
    return min(baseline_candidates, key=_mean_latency)


def build_summary(
    *,
    scenario: str,
    family: str,
    holdout_report: dict[str, Any],
    promotion_speedup_threshold: float = 1.10,
    secondary_speedup_threshold: float = 1.02,
) -> dict[str, Any]:
    policies = holdout_report.get("policies")
    if not isinstance(policies, list) or not policies:
        raise ValueError("holdout_report.policies must be a non-empty list")
    target = _choose_target_policy(policies)
    strongest_baseline = _choose_strongest_baseline(
        policies,
        target_policy_id=str(target["policy_id"]),
    )
    target_mean = _mean_latency(target)
    baseline_mean = _mean_latency(strongest_baseline)
    speedup = baseline_mean / target_mean
    if speedup >= promotion_speedup_threshold:
        verdict = "promote"
    elif speedup >= secondary_speedup_threshold:
        verdict = "secondary_only"
    else:
        verdict = "reject"
    return {
        "scenario": scenario,
        "family": family,
        "best_policy_id": str(target["policy_id"]),
        "best_policy_mean_latency_ms": target_mean,
        "strongest_baseline_policy_id": str(strongest_baseline["policy_id"]),
        "strongest_baseline_mean_latency_ms": baseline_mean,
        "speedup_vs_strongest_baseline": speedup,
        "promotion_speedup_threshold": promotion_speedup_threshold,
        "secondary_speedup_threshold": secondary_speedup_threshold,
        "verdict": verdict,
        "repeat_count": int(holdout_report["repeat_count"]),
        "pass_count": int(holdout_report["pass_count"]),
        "fail_count": int(holdout_report["fail_count"]),
    }


def write_summary(*, output_dir: Path, holdout_report: dict[str, Any], summary: dict[str, Any]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "holdout_report_snapshot.json").write_text(
        json.dumps(holdout_report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# Bounded Cache Scheduler Search",
        "",
        f"- scenario: `{summary['scenario']}`",
        f"- family: `{summary['family']}`",
        f"- best policy: `{summary['best_policy_id']}`",
        f"- strongest baseline: `{summary['strongest_baseline_policy_id']}`",
        f"- best mean latency ms: `{summary['best_policy_mean_latency_ms']}`",
        f"- strongest baseline mean latency ms: `{summary['strongest_baseline_mean_latency_ms']}`",
        f"- speedup vs strongest baseline: `{summary['speedup_vs_strongest_baseline']}`",
        f"- verdict: `{summary['verdict']}`",
        "",
    ]
    (output_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenario",
        required=True,
        choices=(
            "mixed_default",
            "mixed_cache_pressure",
            "voice_repeat_hot",
            "voice_reset_cold",
            "vlm_repeat_hot",
            "vlm_reset_cold",
            "rag_repeat_hot",
            "rag_reset_cold",
        ),
    )
    parser.add_argument(
        "--family",
        required=True,
        choices=(
            "baseline_core",
            "mixed_sparse_search",
            "mixed_large_static_search",
            "rag_sparse_search",
            "voice_diagnostic_only",
        ),
    )
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--repeat-count", type=int, default=3)
    parser.add_argument("--cooldown-seconds", type=float, default=0.0)
    parser.add_argument("--no-measure-step-oracle", action="store_true")
    parser.add_argument("--live-image-path", type=Path)
    parser.add_argument("--app-apk-path", type=Path)
    parser.add_argument("--test-apk-path", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    scheduler = _build_scheduler(repo_root=REPO_ROOT)
    holdout_report = run_rotating_isolated_live_scheduler_stream_holdout(
        stream_requests=build_stream_requests(_scenario_to_stream_name(args.scenario)),
        policies=build_policy_family(args.family),
        output_dir=args.output_dir,
        repeat_count=args.repeat_count,
        cooldown_seconds=args.cooldown_seconds,
        scheduler=scheduler,
        measure_step_oracle=not args.no_measure_step_oracle,
        image_host_path=args.live_image_path,
        app_apk_path=args.app_apk_path,
        test_apk_path=args.test_apk_path,
    )
    summary = build_summary(
        scenario=args.scenario,
        family=args.family,
        holdout_report=holdout_report,
    )
    write_summary(output_dir=args.output_dir, holdout_report=holdout_report, summary=summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
