# Gemma270 CPU Cache-Resident Service

- request count: `8`
- num cpu threads: `8`
- max num tokens: `32`
- max output tokens: `4`
- nocache total latency ms: `11554.777906974778`
- cold-then-warm total latency ms: `6197.5835169432685`
- preloaded-warm measured total latency ms: `5977.224080939777`
- preloaded-warm total including preload ms: `7004.384831932839`
- cold-then-warm speedup vs nocache: `1.864401`
- preloaded-warm speedup vs nocache (measured only): `1.933134`
- preloaded-warm speedup vs nocache (including preload): `1.649649`

## nocache

- measured total latency ms: `11554.777906974778`
- preload latency ms: `0.0`
- total with preload latency ms: `11554.777906974778`
- mean request latency ms: `1444.3472383718472`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 1556.9261380005628 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_01.log |
| 2 | 1398.6273769987747 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_02.log |
| 3 | 1410.625735996291 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_03.log |
| 4 | 1419.7069749934599 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_04.log |
| 5 | 1445.3916669590399 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_05.log |
| 6 | 1451.0998140322044 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_06.log |
| 7 | 1427.6196800055914 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_07.log |
| 8 | 1444.7805199888535 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/nocache/request_08.log |

## cold_then_warm

- measured total latency ms: `6197.5835169432685`
- preload latency ms: `0.0`
- total with preload latency ms: `6197.5835169432685`
- mean request latency ms: `774.6979396179086`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 1029.1289740125649 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_01.log |
| 2 | 723.4007369843312 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_02.log |
| 3 | 749.017976981122 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_03.log |
| 4 | 736.3322050077841 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_04.log |
| 5 | 747.0837769797072 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_05.log |
| 6 | 744.1526729962789 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_06.log |
| 7 | 724.4650599895976 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_07.log |
| 8 | 744.0021139918827 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/cold_then_warm/request_08.log |

## preloaded_warm

- measured total latency ms: `5977.224080939777`
- preload latency ms: `1027.1607509930618`
- total with preload latency ms: `7004.384831932839`
- mean request latency ms: `747.1530101174721`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 1027.1607509930618 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/preload.log |
| 1 | 785.458103986457 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_01.log |
| 2 | 748.1097470154054 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_02.log |
| 3 | 725.1540139550343 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_03.log |
| 4 | 738.7210429878905 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_04.log |
| 5 | 746.3929830119014 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_05.log |
| 6 | 743.6408739886247 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_06.log |
| 7 | 744.9595569632947 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_07.log |
| 8 | 744.7877590311691 | OK. | docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/logs/preloaded_warm/request_08.log |

