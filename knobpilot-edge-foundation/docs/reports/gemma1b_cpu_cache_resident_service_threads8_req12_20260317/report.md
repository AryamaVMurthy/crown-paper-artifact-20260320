# Gemma1B CPU Cache-Resident Service

- request count: `12`
- num cpu threads: `8`
- nocache total latency ms: `344060.81280997023`
- cold-then-warm total latency ms: `23820.42396705947`
- preloaded-warm measured total latency ms: `20308.89163192478`
- preloaded-warm total including preload ms: `25463.415025937138`
- cold-then-warm speedup vs nocache: `14.443942`
- preloaded-warm speedup vs nocache (measured only): `16.941388`
- preloaded-warm speedup vs nocache (including preload): `13.511967`

## nocache

- measured total latency ms: `344060.81280997023`
- preload latency ms: `0.0`
- total with preload latency ms: `344060.81280997023`
- mean request latency ms: `28671.734400830854`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28545.81020498881 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_01.log |
| 2 | 28834.766321990173 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_02.log |
| 3 | 28519.385593011975 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_03.log |
| 4 | 28733.807909011375 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_04.log |
| 5 | 28536.847524985205 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_05.log |
| 6 | 28770.842081983574 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_06.log |
| 7 | 28764.393673976883 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_07.log |
| 8 | 28831.490823009517 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_08.log |
| 9 | 28532.568146008998 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_09.log |
| 10 | 28565.506159007782 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_10.log |
| 11 | 28693.856064986903 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_11.log |
| 12 | 28731.538307009032 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/nocache/request_12.log |

## cold_then_warm

- measured total latency ms: `23820.42396705947`
- preload latency ms: `0.0`
- total with preload latency ms: `23820.42396705947`
- mean request latency ms: `1985.035330588289`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5115.004755993141 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1734.5234109961893 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1651.6725530091207 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1734.890609019203 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_04.log |
| 5 | 1736.2345069996081 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_05.log |
| 6 | 1714.8436620191205 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_06.log |
| 7 | 1671.9571680005174 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_07.log |
| 8 | 1657.0711449894588 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_08.log |
| 9 | 1672.5835760007612 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_09.log |
| 10 | 1744.2927160009276 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_10.log |
| 11 | 1660.265264014015 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_11.log |
| 12 | 1727.084600017406 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/cold_then_warm/request_12.log |

## preloaded_warm

- measured total latency ms: `20308.89163192478`
- preload latency ms: `5154.523394012358`
- total with preload latency ms: `25463.415025937138`
- mean request latency ms: `1692.4076359937317`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5154.523394012358 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/preload.log |
| 1 | 1660.6462319905404 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1651.5622950100806 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1737.381707993336 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1721.2825040041935 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_04.log |
| 5 | 1673.5921529761981 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_05.log |
| 6 | 1695.8668949955609 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_06.log |
| 7 | 1638.9062549860682 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_07.log |
| 8 | 1686.389763985062 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_08.log |
| 9 | 1735.0071459950414 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_09.log |
| 10 | 1691.6406989912502 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_10.log |
| 11 | 1699.117957992712 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_11.log |
| 12 | 1717.4980230047368 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/logs/preloaded_warm/request_12.log |

