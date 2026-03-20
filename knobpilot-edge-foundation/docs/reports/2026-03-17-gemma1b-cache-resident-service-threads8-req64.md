# Gemma1B Cache-Resident Service, 8 Threads, 64 Requests

Date: `2026-03-17`

## Purpose

Extend the same cache-resident `Gemma1B CPU` service policy to a `64`-request warm window and measure the next preload-inclusive end-to-end point.

Configuration:

- `num_cpu_threads = 8`
- `request_count = 64`
- explicit cache residency
- one preload counted honestly

## Artifact

- [report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/report.json)

## Measured Result

- `nocache`: `1838891.144 ms`
- `cold_then_warm`: `113317.071 ms`
- `preloaded_warm` measured traffic only: `109382.283 ms`
- `preloaded_warm` including preload: `114572.591 ms`

Derived speedups:

- `cold_then_warm` vs `nocache`: `16.228x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.812x`
- `preloaded_warm` vs `nocache`, including preload: `16.050x`

## Interpretation

This is the current best single-run policy point in the service optimization surface.

At this horizon, the preload-inclusive result is extremely close to the warm-service ceiling, so further gains from just enlarging the window should be expected to taper sharply.

## Boundary

This remains a peak single-run service result.

The strongest repeated holdout-backed result remains:

- `12.136x` preload-inclusive mean speedup

from the `8`-request, `8`-thread holdout:

- [threads8 req8 holdout](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_holdout_20260317/holdout_report.json)
