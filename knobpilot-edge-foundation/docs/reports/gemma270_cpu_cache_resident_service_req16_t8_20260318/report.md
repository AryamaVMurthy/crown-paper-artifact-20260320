# Gemma270 CPU Cache-Resident Service

- request count: `16`
- num cpu threads: `8`
- max num tokens: `32`
- max output tokens: `4`
- nocache total latency ms: `27834.119013044983`
- cold-then-warm total latency ms: `14525.195422931574`
- preloaded-warm measured total latency ms: `14680.754444154445`
- preloaded-warm total including preload ms: `16016.20681915665`
- cold-then-warm speedup vs nocache: `1.916265`
- preloaded-warm speedup vs nocache (measured only): `1.895960`
- preloaded-warm speedup vs nocache (including preload): `1.737872`

## nocache

- measured total latency ms: `27834.119013044983`
- preload latency ms: `0.0`
- total with preload latency ms: `27834.119013044983`
- mean request latency ms: `1739.6324383153114`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 1478.5790109890513 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_01.log |
| 2 | 1957.3762610089034 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_02.log |
| 3 | 1536.252286983654 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_03.log |
| 4 | 1530.5216260021552 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_04.log |
| 5 | 1494.2394100362435 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_05.log |
| 6 | 1572.5763689843006 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_06.log |
| 7 | 1732.910685997922 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_07.log |
| 8 | 1854.437283007428 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_08.log |
| 9 | 1656.9053790299222 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_09.log |
| 10 | 1951.6288510058075 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_10.log |
| 11 | 1530.4654060164467 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_11.log |
| 12 | 2042.286342009902 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_12.log |
| 13 | 1721.1956389946863 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_13.log |
| 14 | 2193.8124390435405 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_14.log |
| 15 | 1778.8147389655933 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_15.log |
| 16 | 1802.1172849694267 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/nocache/request_16.log |

## cold_then_warm

- measured total latency ms: `14525.195422931574`
- preload latency ms: `0.0`
- total with preload latency ms: `14525.195422931574`
- mean request latency ms: `907.8247139332234`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 1391.943484020885 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_01.log |
| 2 | 1059.3411140143871 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_02.log |
| 3 | 1027.952313015703 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_03.log |
| 4 | 839.6327879745513 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_04.log |
| 5 | 751.0311490041204 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_05.log |
| 6 | 755.0859869807027 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_06.log |
| 7 | 861.9466259842739 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_07.log |
| 8 | 848.7991960137151 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_08.log |
| 9 | 854.612019029446 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_09.log |
| 10 | 899.2379169794731 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_10.log |
| 11 | 784.0091889956966 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_11.log |
| 12 | 773.4103159746155 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_12.log |
| 13 | 804.159403021913 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_13.log |
| 14 | 836.2245119642466 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_14.log |
| 15 | 950.5416859756224 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_15.log |
| 16 | 1087.2677239822224 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/cold_then_warm/request_16.log |

## preloaded_warm

- measured total latency ms: `14680.754444154445`
- preload latency ms: `1335.4523750022054`
- total with preload latency ms: `16016.20681915665`
- mean request latency ms: `917.5471527596528`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 1335.4523750022054 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/preload.log |
| 1 | 1100.0972210313194 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_01.log |
| 2 | 780.556658981368 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_02.log |
| 3 | 781.0539529891685 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_03.log |
| 4 | 886.9617520249449 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_04.log |
| 5 | 1121.3032220257446 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_05.log |
| 6 | 1060.227208014112 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_06.log |
| 7 | 837.9283180111088 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_07.log |
| 8 | 810.2928180014715 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_08.log |
| 9 | 930.2495419979095 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_09.log |
| 10 | 933.8901270530187 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_10.log |
| 11 | 1150.932358985301 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_11.log |
| 12 | 1056.695691018831 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_12.log |
| 13 | 882.1879060124047 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_13.log |
| 14 | 813.7350219767541 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_14.log |
| 15 | 723.4530890127644 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_15.log |
| 16 | 811.1895570182241 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/logs/preloaded_warm/request_16.log |

