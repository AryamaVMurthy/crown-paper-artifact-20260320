# Gemma1B NPU Cache Sweep

- baseline cache state: `nocache`
- best cache state: `warm_cache`
- best latency ms: `61.734`
- best speedup vs baseline: `1.043866`
- warm vs cold speedup: `1.023439`

| cache_state | status | latency_ms | energy_mj | mean_power_mw | response_text | log_path |
| --- | --- | --- | --- | --- | --- | --- |
| nocache | pass | 64.442 | None | None | OK | docs/reports/gemma1b_npu_cache_sweep_20260317/logs/gemma1b_npu_nocache.log |
| cold_cache | pass | 63.181 | None | None | OK | docs/reports/gemma1b_npu_cache_sweep_20260317/logs/gemma1b_npu_cold_cache.log |
| warm_cache | pass | 61.734 | None | None | OK | docs/reports/gemma1b_npu_cache_sweep_20260317/logs/gemma1b_npu_warm_cache.log |
