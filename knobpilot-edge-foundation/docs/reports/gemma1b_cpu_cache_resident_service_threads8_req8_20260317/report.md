# Gemma1B CPU Cache-Resident Service

- request count: `8`
- num cpu threads: `8`
- nocache total latency ms: `229450.6109089998`
- cold-then-warm total latency ms: `16890.544030000456`
- preloaded-warm measured total latency ms: `13567.842406977434`
- preloaded-warm total including preload ms: `18738.17833396606`
- cold-then-warm speedup vs nocache: `13.584560`
- preloaded-warm speedup vs nocache (measured only): `16.911356`
- preloaded-warm speedup vs nocache (including preload): `12.245086`

## nocache

- measured total latency ms: `229450.6109089998`
- preload latency ms: `0.0`
- total with preload latency ms: `229450.6109089998`
- mean request latency ms: `28681.326363624976`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28685.181525012013 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_01.log |
| 2 | 28617.173013015417 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_02.log |
| 3 | 28537.676267995266 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_03.log |
| 4 | 28771.530680998694 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_04.log |
| 5 | 28714.662631973624 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_05.log |
| 6 | 28833.837130019674 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_06.log |
| 7 | 28549.534516001586 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_07.log |
| 8 | 28741.01514398353 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/nocache/request_08.log |

## cold_then_warm

- measured total latency ms: `16890.544030000456`
- preload latency ms: `0.0`
- total with preload latency ms: `16890.544030000456`
- mean request latency ms: `2111.318003750057`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5150.742466998054 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1679.9290280032437 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1638.3178510004655 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1663.154420995852 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_04.log |
| 5 | 1668.7212910037488 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_05.log |
| 6 | 1723.7836699932814 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_06.log |
| 7 | 1718.8357110135257 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_07.log |
| 8 | 1647.059590992285 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/cold_then_warm/request_08.log |

## preloaded_warm

- measured total latency ms: `13567.842406977434`
- preload latency ms: `5170.335926988628`
- total with preload latency ms: `18738.17833396606`
- mean request latency ms: `1695.9803008721792`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5170.335926988628 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/preload.log |
| 1 | 1717.2324669954833 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1709.6810629882384 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1742.3302800161764 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1656.9350869976915 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_04.log |
| 5 | 1657.8832409868483 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_05.log |
| 6 | 1700.410287012346 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_06.log |
| 7 | 1676.2245509889908 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_07.log |
| 8 | 1707.145430991659 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/logs/preloaded_warm/request_08.log |

