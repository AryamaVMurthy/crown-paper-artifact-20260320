# FastVLM CPU Cache-Resident Service

- request count: `4`
- max output tokens: `16`
- max visual tokens: `96`
- nocache total latency ms: `28352.11763397092`
- cold-then-warm total latency ms: `22196.483478997834`
- preloaded-warm measured total latency ms: `22158.10750296805`
- preloaded-warm total including preload ms: `28255.056890950073`
- cold-then-warm speedup vs nocache: `1.277325`
- preloaded-warm speedup vs nocache (measured only): `1.279537`
- preloaded-warm speedup vs nocache (including preload): `1.003435`

## nocache

- measured total latency ms: `28352.11763397092`
- preload latency ms: `0.0`
- total with preload latency ms: `28352.11763397092`
- mean request latency ms: `7088.02940849273`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 7091.024598979857 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/nocache/request_01.log |
| 2 | 6985.77925900463 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/nocache/request_02.log |
| 3 | 7096.368166967295 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/nocache/request_03.log |
| 4 | 7178.945609019138 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/nocache/request_04.log |

## cold_then_warm

- measured total latency ms: `22196.483478997834`
- preload latency ms: `0.0`
- total with preload latency ms: `22196.483478997834`
- mean request latency ms: `5549.1208697494585`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 6078.572581987828 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/cold_then_warm/request_01.log |
| 2 | 5342.0783809851855 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/cold_then_warm/request_02.log |
| 3 | 5397.275299998 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/cold_then_warm/request_03.log |
| 4 | 5378.55721602682 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/cold_then_warm/request_04.log |

## preloaded_warm

- measured total latency ms: `22158.10750296805`
- preload latency ms: `6096.949387982022`
- total with preload latency ms: `28255.056890950073`
- mean request latency ms: `5539.526875742013`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 6096.949387982022 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/preloaded_warm/preload.log |
| 1 | 5452.424719987903 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/preloaded_warm/request_01.log |
| 2 | 5582.447835011408 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/preloaded_warm/request_02.log |
| 3 | 5525.77572100563 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/preloaded_warm/request_03.log |
| 4 | 5597.45922696311 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/logs/preloaded_warm/request_04.log |

