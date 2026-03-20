# Gemma270 NPU Cache Sweep

- baseline cache state: `nocache`
- best cache state: `nocache`
- best latency ms: `51.589`
- best speedup vs baseline: `1.000000`
- warm vs cold speedup: `1.035907`

| cache_state | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| nocache | pass | 51.589 | OK | docs/reports/gemma270_npu_cache_sweep_20260316/logs/gemma270_npu_nocache.log |
| cold_cache | pass | 54.065 | OK | docs/reports/gemma270_npu_cache_sweep_20260316/logs/gemma270_npu_cold_cache.log |
| warm_cache | pass | 52.191 | OK | docs/reports/gemma270_npu_cache_sweep_20260316/logs/gemma270_npu_warm_cache.log |
