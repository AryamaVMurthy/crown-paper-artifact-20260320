# Gemma270 CPU Cache-Resident Service

- request count: `16`
- num cpu threads: `1`
- max num tokens: `32`
- max output tokens: `4`
- nocache total latency ms: `27507.207009068225`
- cold-then-warm total latency ms: `17025.628181057982`
- preloaded-warm measured total latency ms: `16689.727959106676`
- preloaded-warm total including preload ms: `17619.22304908512`
- cold-then-warm speedup vs nocache: `1.615635`
- preloaded-warm speedup vs nocache (measured only): `1.648152`
- preloaded-warm speedup vs nocache (including preload): `1.561204`

## nocache

- measured total latency ms: `27507.207009068225`
- preload latency ms: `0.0`
- total with preload latency ms: `27507.207009068225`
- mean request latency ms: `1719.200438066764`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 1562.1824550325982 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_01.log |
| 2 | 1578.2727409969084 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_02.log |
| 3 | 1554.0936790057458 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_03.log |
| 4 | 1572.3113160347566 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_04.log |
| 5 | 1587.5977230025455 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_05.log |
| 6 | 1635.1802890421823 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_06.log |
| 7 | 1770.7011599559337 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_07.log |
| 8 | 1838.2441099965945 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_08.log |
| 9 | 1760.1018410059623 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_09.log |
| 10 | 1755.499457998667 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_10.log |
| 11 | 1662.6667670207098 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_11.log |
| 12 | 1606.3904570182785 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_12.log |
| 13 | 1756.463649973739 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_13.log |
| 14 | 1907.0401099743322 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_14.log |
| 15 | 2111.5221380023286 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_15.log |
| 16 | 1848.9391150069423 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/nocache/request_16.log |

## cold_then_warm

- measured total latency ms: `17025.628181057982`
- preload latency ms: `0.0`
- total with preload latency ms: `17025.628181057982`
- mean request latency ms: `1064.1017613161239`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 1541.8150990153663 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_01.log |
| 2 | 1012.2550390078686 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_02.log |
| 3 | 1123.4428989700973 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_03.log |
| 4 | 1029.109736031387 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_04.log |
| 5 | 922.8904260089621 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_05.log |
| 6 | 881.9382010260597 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_06.log |
| 7 | 1006.6193930106238 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_07.log |
| 8 | 969.425514980685 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_08.log |
| 9 | 1003.7422690074891 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_09.log |
| 10 | 850.2807659679092 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_10.log |
| 11 | 904.1865739854984 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_11.log |
| 12 | 984.1438489966094 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_12.log |
| 13 | 1033.7784280418418 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_13.log |
| 14 | 1270.4341189819388 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_14.log |
| 15 | 1210.8584950328805 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_15.log |
| 16 | 1280.7073729927652 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/cold_then_warm/request_16.log |

## preloaded_warm

- measured total latency ms: `16689.727959106676`
- preload latency ms: `929.4950899784453`
- total with preload latency ms: `17619.22304908512`
- mean request latency ms: `1043.1079974441673`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 929.4950899784453 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/preload.log |
| 1 | 914.7112630307674 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_01.log |
| 2 | 1011.616304051131 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_02.log |
| 3 | 1178.5671589896083 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_03.log |
| 4 | 1155.8448789874092 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_04.log |
| 5 | 856.1121450038627 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_05.log |
| 6 | 890.4938030173071 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_06.log |
| 7 | 876.8049409845844 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_07.log |
| 8 | 953.7645890377462 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_08.log |
| 9 | 1240.1820920058526 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_09.log |
| 10 | 1324.9151530326344 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_10.log |
| 11 | 1042.1590939513408 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_11.log |
| 12 | 985.2343979873694 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_12.log |
| 13 | 854.206977004651 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_13.log |
| 14 | 1052.865224017296 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_14.log |
| 15 | 1352.0162819768302 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_15.log |
| 16 | 1000.2336560282856 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req16_t1_20260318/logs/preloaded_warm/request_16.log |

