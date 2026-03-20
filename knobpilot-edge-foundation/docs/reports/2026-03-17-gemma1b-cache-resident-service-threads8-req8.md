# Gemma1B Cache-Resident Service, 8 Threads, 8 Requests

Date: `2026-03-17`

## Setup

This extends the earlier cache-resident `Gemma1B CPU` service slice with:

- explicit `num_cpu_threads = 8`
- `8` repeated requests per service window
- the same exact-output control prompt:
  - `Reply exactly with OK.`

The goal is to improve the preload-inclusive service win by combining:

- the dominant `Gemma1B CPU` cache effect
- with the strongest retained CPU threading setting
- and better preload amortization across a longer request window

## Implementation

Runner:

- [run_live_device_gemma1b_cpu_cache_resident_service.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_cpu_cache_resident_service.py)

The runner now accepts:

- `--num-cpu-threads`
- `--request-count`

and measures:

1. `nocache`
2. `cold_then_warm`
3. `preloaded_warm`

## Verification

Targeted test:

- [test_run_live_device_gemma1b_cpu_cache_resident_service.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_device_gemma1b_cpu_cache_resident_service.py)

Command:

- `python3 -m unittest scripts.tests.test_run_live_device_gemma1b_cpu_cache_resident_service -v`

Result:

- `1/1` passing

Live artifacts:

- single run:
  - [report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/report.json)
- 2-run holdout:
  - [holdout_report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_holdout_20260317/holdout_report.json)

## Single-Run Result

- `nocache`: `229450.611 ms`
- `cold_then_warm`: `16890.544 ms`
- `preloaded_warm` measured traffic only: `13567.842 ms`
- `preloaded_warm` including preload: `18738.178 ms`

Single-run speedups:

- `cold_then_warm` vs `nocache`: `13.585x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.911x`
- `preloaded_warm` vs `nocache`, including preload: `12.245x`

## 2-Run Holdout

Mean totals:

- `nocache`: `229446.408 ms`
- `cold_then_warm`: `16819.345 ms`
- `preloaded_warm` measured traffic only: `13732.743 ms`
- `preloaded_warm` including preload: `18906.080 ms`

Mean speedups:

- `cold_then_warm` vs `nocache`: `13.642x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.708x`
- `preloaded_warm` vs `nocache`, including preload: `12.136x`

Holdout spread:

- preload-inclusive speedup: `12.094x` to `12.178x`
- measured-only warm speedup: `16.695x` to `16.721x`

## Takeaway

This is now the strongest verified end-to-end optimization result from the session:

- keep `Gemma1B CPU` cache-resident,
- use `8` CPU threads,
- preload once before an `8`-request service window,
- and the service remains about `12.14x` faster than `nocache` even after counting preload.

This result is stronger than the earlier 4-request service slice because the preload cost is better amortized while the warm per-request latency stays low and stable.
