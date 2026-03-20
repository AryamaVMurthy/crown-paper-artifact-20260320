# Gemma1B Cache-Resident Service, 8 Threads, 24 Requests

Date: `2026-03-17`

## Purpose

Extend the proven `Gemma1B CPU` cache-resident service system to a longer warm request window and measure whether preload-inclusive speedup continues improving.

Configuration:

- `num_cpu_threads = 8`
- `request_count = 24`
- explicit cache residency
- one preload counted honestly

## Artifact

- [report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/report.json)

## Measured Result

- `nocache`: `688657.024 ms`
- `cold_then_warm`: `44309.212 ms`
- `preloaded_warm` measured traffic only: `40928.321 ms`
- `preloaded_warm` including preload: `46140.575 ms`

Derived speedups:

- `cold_then_warm` vs `nocache`: `15.542x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.826x`
- `preloaded_warm` vs `nocache`, including preload: `14.925x`

## Interpretation

This is the current best single-run policy point in the measured service optimization surface.

The trend continues:

- warm steady-state latency is already saturated,
- larger request windows improve preload-inclusive speedup by amortizing the one-time preload cost,
- and the system still remains under the same stable exact-output control workload.

## Boundary

This is a peak single-run service result.

The repeated holdout-backed result remains the `8`-request configuration:

- preload-inclusive mean speedup: `12.136x`

from:

- [threads8 req8 holdout](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_holdout_20260317/holdout_report.json)
