# Gemma1B Cache-Resident Service Optimization

Date: `2026-03-17`

## Goal

Find a real end-to-end optimization path that produces a heavy measured speedup by exploiting the strongest retained knob in the repo: `Gemma1B CPU warm cache`.

## Why This Slice

The retained mixed multimodal scheduler suite is already close to saturated:

- the support-aware cache-aware baseline is oracle-matching on the retained `default` stream,
- repeated FastVLM and voice warm-state effects are weak,
- and manifest-level serialized preload execution is too expensive unless aggressively suppressed.

That means the most credible remaining heavy-speedup path is a service-style control workload that can honestly exploit the measured `Gemma1B CPU` cache effect.

## Implemented System

I added a dedicated live-device benchmark runner:

- [run_live_device_gemma1b_cpu_cache_resident_service.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_cpu_cache_resident_service.py)

The benchmark measures a simple exact-output control service using the stable prompt:

- `Reply exactly with OK.`

It evaluates three modes across repeated requests:

1. `nocache`
   - each request runs with `disable_cache=true`
2. `cold_then_warm`
   - cache directory is reset once
   - first request builds cache
   - later requests reuse the built cache
3. `preloaded_warm`
   - cache directory is reset once
   - one explicit preload builds cache before measured traffic
   - measured traffic runs fully warm

This exposes both:

- the raw warm-service benefit,
- and the preload-inclusive end-to-end service benefit.

## Verification

Test coverage:

- [test_run_live_device_gemma1b_cpu_cache_resident_service.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_device_gemma1b_cpu_cache_resident_service.py)
- combined verification:
  - `python3 -m unittest scripts.tests.test_run_live_device_gemma1b_cpu_cache_resident_service tests.test_live_scheduler_streams tests.test_warm_set_scheduler tests.test_live_scheduler_baselines tests.test_knobpilot_foundation -v`
  - result: `29/29` passing

Live reports:

- single run:
  - [service report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_20260317/report.json)
- 3-run holdout:
  - [service holdout](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json)

## Measured Results

### Single Run, 4 Requests

- `nocache`: `114543.885 ms`
- `cold_then_warm`: `10416.250 ms`
- `preloaded_warm` measured traffic only: `6895.376 ms`
- `preloaded_warm` including preload: `12053.152 ms`

Single-run speedups:

- `cold_then_warm` vs `nocache`: `10.997x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.612x`
- `preloaded_warm` vs `nocache`, including preload: `9.503x`

### 3-Run Holdout, 4 Requests per Run

Mean totals:

- `nocache`: `114757.725 ms`
- `cold_then_warm`: `10410.532 ms`
- `preloaded_warm` measured traffic only: `6911.845 ms`
- `preloaded_warm` including preload: `12100.389 ms`

Mean speedups:

- `cold_then_warm` vs `nocache`: `11.023x`
- `preloaded_warm` vs `nocache`, measured traffic only: `16.604x`
- `preloaded_warm` vs `nocache`, including preload: `9.484x`

Range across holdout:

- preload-inclusive speedup stayed between `9.457x` and `9.511x`
- measured-only warm speedup stayed between `16.484x` and `16.781x`

## What Changed Systemically

The effective optimization is not a new model. It is a runtime policy:

- treat `Gemma1B CPU` as a cache-resident service,
- keep its explicit cache directory alive across requests,
- and optionally pay one preload/build step before traffic starts.

That turns a pathological `nocache` service into a stable warm-cache service with an approximately `9.5x` preload-inclusive end-to-end speedup over four requests.

## Bounded Claim

This heavy speedup is real, but it applies to the new `Gemma1B CPU control service` slice, not to the retained mixed multimodal scheduler suite.

For the retained suite:

- the strongest verified scheduler improvement remains the guarded warmset fix over naive serialized preload:
  - `3.291x` on `voice_repeat_hot`
  - `1.321x` on `default`

For the new service slice:

- explicit cache residency is the dominant optimization and produces the largest measured end-to-end gain in this session.
