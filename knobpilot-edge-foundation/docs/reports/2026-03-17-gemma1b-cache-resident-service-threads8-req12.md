# Gemma1B Cache-Resident Service, 8 Threads, 12 Requests

Date: `2026-03-17`

## Purpose

Push the preload-inclusive end-to-end speedup higher by extending the `Gemma1B CPU` cache-resident service window from `8` requests to `12` requests while keeping:

- `num_cpu_threads = 8`
- explicit cache residency
- one-time preload before measured traffic

## Artifact

- [report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/report.json)

## Measured Result

- `nocache`: `344060.813 ms`
- `cold_then_warm`: `23820.424 ms`
- `preloaded_warm` measured traffic only: `20308.892 ms`
- `preloaded_warm` including preload: `25463.415 ms`

Derived speedups:

- `cold_then_warm` vs `nocache`: `14.444x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.941x`
- `preloaded_warm` vs `nocache`, including preload: `13.512x`

## Interpretation

This is the current peak single-run result in the session.

It is stronger than the `8`-request holdout because the one-time preload cost is amortized across a larger warm request window, while warm per-request latency remains low.

## Boundary

This `13.512x` result is a single-run peak on the service slice.

The most stable repeated result remains the `8`-request holdout:

- preload-inclusive mean speedup: `12.136x`

from:

- [threads8 req8 holdout](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_holdout_20260317/holdout_report.json)
