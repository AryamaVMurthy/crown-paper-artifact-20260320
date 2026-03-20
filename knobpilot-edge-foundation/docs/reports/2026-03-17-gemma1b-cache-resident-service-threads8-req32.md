# Gemma1B Cache-Resident Service, 8 Threads, 32 Requests

Date: `2026-03-17`

## Purpose

Extend the same proven cache-resident `Gemma1B CPU` service policy to a `32`-request warm window and measure the next preload-inclusive end-to-end point.

Configuration:

- `num_cpu_threads = 8`
- `request_count = 32`
- explicit cache residency
- one preload counted honestly

## Artifact

- [report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/report.json)

## Measured Result

- `nocache`: `919269.884 ms`
- `cold_then_warm`: `57963.067 ms`
- `preloaded_warm` measured traffic only: `54570.010 ms`
- `preloaded_warm` including preload: `59783.592 ms`

Derived speedups:

- `cold_then_warm` vs `nocache`: `15.860x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.846x`
- `preloaded_warm` vs `nocache`, including preload: `15.377x`

## Interpretation

This is the current best single-run policy point in the measured service optimization surface.

The improvement over the `24`-request point is smaller than earlier jumps, which is evidence that the system is moving closer to its warm-service asymptote rather than opening a new regime.

## Boundary

This remains a peak single-run service result.

The strongest repeated holdout-backed service result is still:

- `12.136x` preload-inclusive mean speedup

from the `8`-request, `8`-thread holdout:

- [threads8 req8 holdout](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_holdout_20260317/holdout_report.json)
