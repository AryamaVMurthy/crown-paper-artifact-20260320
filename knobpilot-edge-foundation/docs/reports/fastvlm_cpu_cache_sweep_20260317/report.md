# FastVLM CPU Cache Sweep

- baseline cache state: `nocache`
- best cache state: `warm_cache`
- best latency ms: `5291.97828200995`
- best speedup vs baseline: `1.332956`
- warm vs cold speedup: `1.115323`

| cache_state | status | latency_ms | energy_mj | mean_power_mw | response_text | log_path |
| --- | --- | --- | --- | --- | --- | --- |
| nocache | pass | 7053.9726199931465 | 0.0 | 0.0 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_sweep_20260317/logs/fastvlm_cpu_nocache.log |
| cold_cache | pass | 5902.264866017504 | 0.0 | 0.0 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_sweep_20260317/logs/fastvlm_cpu_cold_cache.log |
| warm_cache | pass | 5291.97828200995 | 0.0 | 0.0 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_sweep_20260317/logs/fastvlm_cpu_warm_cache.log |
