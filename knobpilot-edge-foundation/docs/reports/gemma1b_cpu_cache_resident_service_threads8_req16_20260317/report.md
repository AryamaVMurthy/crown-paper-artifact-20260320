# Gemma1B CPU Cache-Resident Service

- request count: `16`
- num cpu threads: `8`
- nocache total latency ms: `459099.5261000644`
- cold-then-warm total latency ms: `30653.26847700635`
- preloaded-warm measured total latency ms: `27115.085208031815`
- preloaded-warm total including preload ms: `32272.61323403218`
- cold-then-warm speedup vs nocache: `14.977180`
- preloaded-warm speedup vs nocache (measured only): `16.931517`
- preloaded-warm speedup vs nocache (including preload): `14.225669`

## nocache

- measured total latency ms: `459099.5261000644`
- preload latency ms: `0.0`
- total with preload latency ms: `459099.5261000644`
- mean request latency ms: `28693.720381254025`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28495.875319000334 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_01.log |
| 2 | 28859.788180998294 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_02.log |
| 3 | 28520.31821300625 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_03.log |
| 4 | 28741.04625399923 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_04.log |
| 5 | 28701.67856500484 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_05.log |
| 6 | 28762.89194400306 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_06.log |
| 7 | 28834.013755986234 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_07.log |
| 8 | 28741.67244200362 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_08.log |
| 9 | 28554.684675007593 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_09.log |
| 10 | 28778.209287003847 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_10.log |
| 11 | 28754.82936599292 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_11.log |
| 12 | 28695.83882202278 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_12.log |
| 13 | 28562.77054201928 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_13.log |
| 14 | 28872.827043000143 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_14.log |
| 15 | 28661.487120989477 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_15.log |
| 16 | 28561.5945700265 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/nocache/request_16.log |

## cold_then_warm

- measured total latency ms: `30653.26847700635`
- preload latency ms: `0.0`
- total with preload latency ms: `30653.26847700635`
- mean request latency ms: `1915.8292798128969`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5193.518296990078 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1685.1076080056373 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1706.435200991109 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1683.1762499932665 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_04.log |
| 5 | 1694.944047019817 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_05.log |
| 6 | 1743.7313169939443 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_06.log |
| 7 | 1691.1850980250165 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_07.log |
| 8 | 1671.3931580015924 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_08.log |
| 9 | 1774.6109520085156 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_09.log |
| 10 | 1680.842045985628 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_10.log |
| 11 | 1728.0175460036844 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_11.log |
| 12 | 1688.0648609949276 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_12.log |
| 13 | 1651.9658220058773 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_13.log |
| 14 | 1719.3801779940259 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_14.log |
| 15 | 1684.5070609997492 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_15.log |
| 16 | 1656.389034993481 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/cold_then_warm/request_16.log |

## preloaded_warm

- measured total latency ms: `27115.085208031815`
- preload latency ms: `5157.528026000364`
- total with preload latency ms: `32272.61323403218`
- mean request latency ms: `1694.6928255019884`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5157.528026000364 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/preload.log |
| 1 | 1724.840871989727 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1701.6549039981328 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1658.4695760102477 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1758.7142160045914 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_04.log |
| 5 | 1660.8714459871408 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_05.log |
| 6 | 1659.0224709943868 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_06.log |
| 7 | 1675.9384229953866 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_07.log |
| 8 | 1728.90163899865 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_08.log |
| 9 | 1680.9409620182123 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_09.log |
| 10 | 1657.0490400190465 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_10.log |
| 11 | 1665.8676990191452 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_11.log |
| 12 | 1781.9596790068317 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_12.log |
| 13 | 1705.6215519842226 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_13.log |
| 14 | 1671.6461830073968 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_14.log |
| 15 | 1637.6991709985305 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_15.log |
| 16 | 1745.8873750001658 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/logs/preloaded_warm/request_16.log |

