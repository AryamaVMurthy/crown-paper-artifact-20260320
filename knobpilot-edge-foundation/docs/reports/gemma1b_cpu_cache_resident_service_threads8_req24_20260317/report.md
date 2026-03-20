# Gemma1B CPU Cache-Resident Service

- request count: `24`
- num cpu threads: `8`
- nocache total latency ms: `688657.0239730354`
- cold-then-warm total latency ms: `44309.2120620131`
- preloaded-warm measured total latency ms: `40928.32121101674`
- preloaded-warm total including preload ms: `46140.5751320126`
- cold-then-warm speedup vs nocache: `15.542073`
- preloaded-warm speedup vs nocache (measured only): `16.825929`
- preloaded-warm speedup vs nocache (including preload): `14.925194`

## nocache

- measured total latency ms: `688657.0239730354`
- preload latency ms: `0.0`
- total with preload latency ms: `688657.0239730354`
- mean request latency ms: `28694.04266554314`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28518.30855201115 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_01.log |
| 2 | 28677.509121014737 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_02.log |
| 3 | 28775.0497990055 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_03.log |
| 4 | 28541.08979200828 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_04.log |
| 5 | 28877.98799801385 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_05.log |
| 6 | 28603.976282989606 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_06.log |
| 7 | 28853.286320983898 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_07.log |
| 8 | 28779.051800986053 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_08.log |
| 9 | 28564.90865800879 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_09.log |
| 10 | 28761.517013976118 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_10.log |
| 11 | 28829.592082998715 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_11.log |
| 12 | 28563.936324993847 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_12.log |
| 13 | 28576.917652011616 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_13.log |
| 14 | 28560.747937997803 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_14.log |
| 15 | 28563.02178799524 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_15.log |
| 16 | 28742.398314003367 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_16.log |
| 17 | 28892.935026990017 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_17.log |
| 18 | 28722.342071996536 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_18.log |
| 19 | 28607.694441016065 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_19.log |
| 20 | 28726.369932992384 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_20.log |
| 21 | 28752.532460028306 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_21.log |
| 22 | 28760.333061014535 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_22.log |
| 23 | 28852.976071997546 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_23.log |
| 24 | 28552.541468001436 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/nocache/request_24.log |

## cold_then_warm

- measured total latency ms: `44309.2120620131`
- preload latency ms: `0.0`
- total with preload latency ms: `44309.2120620131`
- mean request latency ms: `1846.217169250546`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5188.518105016556 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1696.2689030042384 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1749.6207779913675 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1740.8582929929253 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_04.log |
| 5 | 1674.5082709821872 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_05.log |
| 6 | 1742.8316810110118 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_06.log |
| 7 | 1736.7477889929432 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_07.log |
| 8 | 1728.5388440068346 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_08.log |
| 9 | 1690.2632470009848 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_09.log |
| 10 | 1689.5285419886932 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_10.log |
| 11 | 1674.6934920083731 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_11.log |
| 12 | 1681.8395089940168 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_12.log |
| 13 | 1732.0586319838185 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_13.log |
| 14 | 1697.8725749941077 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_14.log |
| 15 | 1689.1314430104103 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_15.log |
| 16 | 1691.5419470169581 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_16.log |
| 17 | 1701.771544991061 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_17.log |
| 18 | 1694.6557930205017 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_18.log |
| 19 | 1663.5099280101713 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_19.log |
| 20 | 1689.713933999883 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_20.log |
| 21 | 1682.6211310108192 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_21.log |
| 22 | 1707.7496349811554 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_22.log |
| 23 | 1686.3365879980847 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_23.log |
| 24 | 1678.031457006 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/cold_then_warm/request_24.log |

## preloaded_warm

- measured total latency ms: `40928.32121101674`
- preload latency ms: `5212.253920995863`
- total with preload latency ms: `46140.5751320126`
- mean request latency ms: `1705.3467171256973`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5212.253920995863 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/preload.log |
| 1 | 1649.7663309855852 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1729.9996840010863 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1660.535816976335 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1651.1841600004118 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_04.log |
| 5 | 1700.190006988123 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_05.log |
| 6 | 1745.8562300016638 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_06.log |
| 7 | 1686.3253680057824 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_07.log |
| 8 | 1738.496567006223 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_08.log |
| 9 | 1750.5141100264154 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_09.log |
| 10 | 1671.4398089970928 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_10.log |
| 11 | 1737.6436390040908 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_11.log |
| 12 | 1685.8477469941135 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_12.log |
| 13 | 1728.482636011904 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_13.log |
| 14 | 1745.7608830009121 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_14.log |
| 15 | 1632.5806160166394 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_15.log |
| 16 | 1716.8260190228466 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_16.log |
| 17 | 1643.1850280205254 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_17.log |
| 18 | 1805.4859670228325 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_18.log |
| 19 | 1692.0928779873066 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_19.log |
| 20 | 1687.850343005266 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_20.log |
| 21 | 1691.9294169929344 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_21.log |
| 22 | 1739.1833329747897 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_22.log |
| 23 | 1679.28342698724 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_23.log |
| 24 | 1757.8611949866172 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/logs/preloaded_warm/request_24.log |

