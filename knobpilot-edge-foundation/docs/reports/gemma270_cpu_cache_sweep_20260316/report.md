# Gemma270 CPU Cache Sweep

- baseline cache state: `nocache`
- best cache state: `warm_cache`
- best latency ms: `749.7235250048107`
- best speedup vs baseline: `2.063372`
- warm vs cold speedup: `1.372275`

| cache_state | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| nocache | pass | 1546.9585300015751 | OK. | docs/reports/gemma270_cpu_cache_sweep_20260316/logs/gemma270_cpu_nocache.log |
| cold_cache | pass | 1028.826535999542 | OK. | docs/reports/gemma270_cpu_cache_sweep_20260316/logs/gemma270_cpu_cold_cache.log |
| warm_cache | pass | 749.7235250048107 | OK. | docs/reports/gemma270_cpu_cache_sweep_20260316/logs/gemma270_cpu_warm_cache.log |
