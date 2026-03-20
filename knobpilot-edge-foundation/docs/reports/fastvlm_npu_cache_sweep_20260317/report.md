# FastVLM NPU Cache Sweep

- baseline cache state: `nocache`
- best cache state: `cold_cache`
- best latency ms: `5984.853458008729`
- best speedup vs baseline: `1.008676`
- warm vs cold speedup: `0.996946`

| cache_state | status | latency_ms | energy_mj | mean_power_mw | response_text | log_path |
| --- | --- | --- | --- | --- | --- | --- |
| nocache | pass | 6036.775149987079 | 38.795 | 6.426 | A man with a beard and mustache, wearing a hoodie, sits on a | docs/reports/fastvlm_npu_cache_sweep_20260317/logs/fastvlm_npu_nocache.log |
| cold_cache | fail | 5984.853458008729 | 0.0 | 0.0 | A man with a beard and mustache, wearing a hoodie, sits on a | docs/reports/fastvlm_npu_cache_sweep_20260317/logs/fastvlm_npu_cold_cache.log |
| warm_cache | fail | 6003.186176007148 | 0.0 | 0.0 | A man with a beard and mustache, wearing a hoodie, sits on a | docs/reports/fastvlm_npu_cache_sweep_20260317/logs/fastvlm_npu_warm_cache.log |
