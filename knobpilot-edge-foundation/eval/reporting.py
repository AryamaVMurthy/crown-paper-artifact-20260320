"""Helpers for before/after benchmark comparison bundles."""

from __future__ import annotations


def build_before_after_comparison(
    baseline: dict[str, float | int | str],
    candidate: dict[str, float | int | str],
) -> dict[str, float | int | str]:
    """Build a deterministic before/after comparison row."""

    baseline_latency = float(baseline["total_latency_ms"])
    candidate_latency = float(candidate["total_latency_ms"])
    if candidate_latency <= 0.0:
        raise ValueError("Candidate latency must be positive")

    return {
        "baseline_label": str(baseline["label"]),
        "candidate_label": str(candidate["label"]),
        "baseline_latency_ms": baseline_latency,
        "candidate_latency_ms": candidate_latency,
        "latency_speedup": baseline_latency / candidate_latency,
        "latency_delta_ms": baseline_latency - candidate_latency,
        "baseline_peak_memory_mb": float(baseline["peak_memory_mb"]),
        "candidate_peak_memory_mb": float(candidate["peak_memory_mb"]),
        "memory_delta_mb": float(baseline["peak_memory_mb"]) - float(candidate["peak_memory_mb"]),
        "baseline_quality_score": float(baseline["quality_score"]),
        "candidate_quality_score": float(candidate["quality_score"]),
        "quality_delta": float(candidate["quality_score"]) - float(baseline["quality_score"]),
        "baseline_failure_count": int(baseline["failure_count"]),
        "candidate_failure_count": int(candidate["failure_count"]),
    }
