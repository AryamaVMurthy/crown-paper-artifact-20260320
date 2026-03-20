# FastVLM CPU Cache-Resident Service

- request count: `8`
- max output tokens: `16`
- max visual tokens: `96`
- nocache total latency ms: `69203.1610380509`
- cold-then-warm total latency ms: `48131.02291000541`
- preloaded-warm measured total latency ms: `47502.897179918364`
- preloaded-warm total including preload ms: `54002.52067792462`
- cold-then-warm speedup vs nocache: `1.437808`
- preloaded-warm speedup vs nocache (measured only): `1.456820`
- preloaded-warm speedup vs nocache (including preload): `1.281480`

## nocache

- measured total latency ms: `69203.1610380509`
- preload latency ms: `0.0`
- total with preload latency ms: `69203.1610380509`
- mean request latency ms: `8650.395129756362`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 8848.318646021653 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_01.log |
| 2 | 8529.169452027418 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_02.log |
| 3 | 8899.385422002524 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_03.log |
| 4 | 8417.406105028931 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_04.log |
| 5 | 8594.67818198027 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_05.log |
| 6 | 8487.955625983886 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_06.log |
| 7 | 8677.832674991805 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_07.log |
| 8 | 8748.414930014405 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/nocache/request_08.log |

## cold_then_warm

- measured total latency ms: `48131.02291000541`
- preload latency ms: `0.0`
- total with preload latency ms: `48131.02291000541`
- mean request latency ms: `6016.377863750677`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 6977.678709023166 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_01.log |
| 2 | 5938.300114998128 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_02.log |
| 3 | 5873.567348986398 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_03.log |
| 4 | 5881.445206003264 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_04.log |
| 5 | 5858.5775550454855 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_05.log |
| 6 | 5881.418411969207 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_06.log |
| 7 | 5857.405857008416 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_07.log |
| 8 | 5862.629706971347 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_08.log |

## preloaded_warm

- measured total latency ms: `47502.897179918364`
- preload latency ms: `6499.623498006258`
- total with preload latency ms: `54002.52067792462`
- mean request latency ms: `5937.8621474897955`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 6499.623498006258 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/preload.log |
| 1 | 5896.527812001295 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_01.log |
| 2 | 5911.901001993101 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_02.log |
| 3 | 5937.960670969915 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_03.log |
| 4 | 5944.8046969482675 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_04.log |
| 5 | 5951.050601026509 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_05.log |
| 6 | 5963.404355978128 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_06.log |
| 7 | 5923.433932010084 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_07.log |
| 8 | 5973.814108991064 | A man with a beard and dark hair, wearing a black jacket, is sitting | docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_08.log |

