# Gemma1B CPU Cache-Resident Service

- request count: `4`
- nocache total latency ms: `114543.8847829646`
- cold-then-warm total latency ms: `10416.249828005675`
- preloaded-warm measured total latency ms: `6895.376436004881`
- preloaded-warm total including preload ms: `12053.152345004492`
- cold-then-warm speedup vs nocache: `10.996653`
- preloaded-warm speedup vs nocache (measured only): `16.611694`
- preloaded-warm speedup vs nocache (including preload): `9.503230`

## nocache

- measured total latency ms: `114543.8847829646`
- preload latency ms: `0.0`
- total with preload latency ms: `114543.8847829646`
- mean request latency ms: `28635.97119574115`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28870.755672978703 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/nocache/request_01.log |
| 2 | 28571.787708991906 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/nocache/request_02.log |
| 3 | 28520.040670002345 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/nocache/request_03.log |
| 4 | 28581.300730991643 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/nocache/request_04.log |

## cold_then_warm

- measured total latency ms: `10416.249828005675`
- preload latency ms: `0.0`
- total with preload latency ms: `10416.249828005675`
- mean request latency ms: `2604.062457001419`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5237.256511987653 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1768.6183569894638 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1714.0075040224474 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1696.3674550061114 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/cold_then_warm/request_04.log |

## preloaded_warm

- measured total latency ms: `6895.376436004881`
- preload latency ms: `5157.775908999611`
- total with preload latency ms: `12053.152345004492`
- mean request latency ms: `1723.8441090012202`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5157.775908999611 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/preloaded_warm/preload.log |
| 1 | 1719.3345570121892 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1730.9178459981922 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1693.2545710005797 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1751.8694619939197 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_20260317/logs/preloaded_warm/request_04.log |

