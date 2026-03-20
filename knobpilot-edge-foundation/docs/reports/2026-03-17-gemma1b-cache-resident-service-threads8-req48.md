# Gemma1B Cache-Resident Service, 8 Threads, 48 Requests

Date: `2026-03-17`

## Purpose

Extend the same cache-resident `Gemma1B CPU` service policy to a `48`-request warm window and measure the next preload-inclusive end-to-end point.

Configuration:

- `num_cpu_threads = 8`
- `request_count = 48`
- explicit cache residency
- one preload counted honestly

## Artifact

- [report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/report.json)

## Measured Result

- `nocache`: `1378189.191 ms`
- `cold_then_warm`: `85356.365 ms`
- `preloaded_warm` measured traffic only: `81625.234 ms`
- `preloaded_warm` including preload: `86748.613 ms`

Derived speedups:

- `cold_then_warm` vs `nocache`: `16.146x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.884x`
- `preloaded_warm` vs `nocache`, including preload: `15.887x`

## Interpretation

This is the current best single-run policy point in the service optimization surface.

The preload-inclusive result is now very close to the warm-service ceiling, which is why each longer horizon still helps but by a smaller increment than earlier jumps.

## Boundary

This is a peak single-run service result.

The repeated holdout-backed result remains:

- `12.136x` preload-inclusive mean speedup

from the `8`-request, `8`-thread holdout:

- [threads8 req8 holdout](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_holdout_20260317/holdout_report.json)
