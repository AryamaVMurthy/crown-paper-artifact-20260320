# 2026-03-17 FastVLM and Gemma1B Cache/Preload Results

## Scope

This report extends the measured Gemma270 cache-state work to:

- `fastvlm.cpu`
- `fastvlm.npu`
- `gemma1b.cpu`
- `gemma1b.npu`
- retained workload-level preload comparisons with `smart_preload` disabled and enabled

All measurements below are from fresh live-device runs on March 17, 2026 after refreshing the device-side `litert_lm_advanced_main` binary in:

- `/data/local/tmp/vlm_phase1/litert_lm_advanced_main`
- `/data/local/tmp/graphpilot_edge/litert_lm_advanced_main`

## Per-model cache sweeps

### FastVLM CPU

Source: `docs/reports/fastvlm_cpu_cache_sweep_20260317/report.json`

- `nocache`: `7053.973 ms`
- `cold_cache`: `5902.265 ms`
- `warm_cache`: `5291.978 ms`
- best state: `warm_cache`
- best speedup vs `nocache`: `1.332956x`
- `warm_cache` vs `cold_cache`: `1.115323x`

### FastVLM NPU

Source: `docs/reports/fastvlm_npu_cache_sweep_20260317/report.json`

- `nocache`: `6036.775 ms`
- `cold_cache`: `5984.853 ms`
- `warm_cache`: `6003.186 ms`
- summary status: `fail`
- reason: `cache_dir` is accepted, but no cache build/load markers are emitted on either cold or warm runs
- measured latency delta vs `nocache` is only `1.008676x` at best, and the runtime remains non-observable for cache-state claims on this lane

### Gemma1B CPU

Source: `docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json`

- `nocache`: `11986.009 ms`
- `cold_cache`: `2777.649 ms`
- `warm_cache`: `1428.670 ms`
- best state: `warm_cache`
- best speedup vs `nocache`: `8.389624x`
- `warm_cache` vs `cold_cache`: `1.944220x`

### Gemma1B NPU

Source: `docs/reports/gemma1b_npu_cache_sweep_20260317/report.json`

- `nocache`: `64.442 ms`
- `cold_cache`: `63.181 ms`
- `warm_cache`: `61.734 ms`
- best state: `warm_cache`
- best speedup vs `nocache`: `1.043866x`
- `warm_cache` vs `cold_cache`: `1.023439x`

## Workload-level preload comparison

Sources:

- `docs/reports/preload_vs_no_preload_20260317/no_preload/report.json`
- `docs/reports/preload_vs_no_preload_20260317/smart_preload/report.json`

### First-request latency: smart preload vs no preload

- `vlm_one_shot`: `5622.561 ms` -> `5102.765 ms` (`1.101866x`, `519.796 ms` faster)
- `voice_assistant`: `671.169 ms` -> `662.214 ms` (`1.013523x`, `8.955 ms` faster)
- `multimodal_rag`: `6697.408 ms` -> `6626.606 ms` (`1.010684x`, `70.801 ms` faster)

### Follow-up behavior inside each mode

No preload:

- `vlm_one_shot`: `1.098415x` follow-up speedup
- `voice_assistant`: `1.045205x` follow-up speedup
- `multimodal_rag`: `1.044568x` follow-up speedup

Smart preload:

- `vlm_one_shot`: `0.974484x` follow-up speedup
- `voice_assistant`: `1.017665x` follow-up speedup
- `multimodal_rag`: `0.992474x` follow-up speedup

Interpretation:

- `smart_preload` helps the first retained request on all three workloads.
- The strongest first-request gain is `vlm_one_shot`, consistent with the stronger `fastvlm.cpu` cache effect.
- `smart_preload` does not improve steady-state follow-up latency on the retained workloads; its value is primarily cold-start reduction.

## Current conclusions

- `fastvlm.cpu` now has a fully working three-state cache sweep with explicit cache observability and a real `1.332956x` best-vs-nocache win.
- `gemma1b.cpu` shows the largest direct cache benefit in this slice at `8.389624x` best-vs-nocache.
- `gemma1b.npu` is support-safe and measurable, but the cache win is modest at `1.043866x`.
- `fastvlm.npu` remains a negative result for cache-state claims: the lane executes successfully, but the runtime does not expose cache build/load observability, so it should not be used as a positive cache-aware headline result.
- `smart_preload` is worthwhile for cold-started retained requests, especially the VLM path, but should be framed as a startup optimization rather than a steady-state throughput win.
