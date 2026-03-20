# Gemma1B CPU Cache Sweep

- baseline cache state: `nocache`
- best cache state: `warm_cache`
- best latency ms: `1428.670499008149`
- best speedup vs baseline: `8.389624`
- warm vs cold speedup: `1.944220`

| cache_state | status | latency_ms | energy_mj | mean_power_mw | response_text | log_path |
| --- | --- | --- | --- | --- | --- | --- |
| nocache | pass | 11986.00898499717 | None | None | OK. | docs/reports/gemma1b_cpu_cache_sweep_20260317/logs/gemma1b_cpu_nocache.log |
| cold_cache | pass | 2777.649105992168 | None | None | OK. | docs/reports/gemma1b_cpu_cache_sweep_20260317/logs/gemma1b_cpu_cold_cache.log |
| warm_cache | pass | 1428.670499008149 | None | None | OK. | docs/reports/gemma1b_cpu_cache_sweep_20260317/logs/gemma1b_cpu_warm_cache.log |
