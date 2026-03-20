# Gemma1B Resident-Window Scheduler

- request count: `8`
- num cpu threads: `8`
- recommended policy: `cold_then_warm`
- predicted speedup vs nocache: `13.584560`
- measured speedup vs nocache: `8.996351`
- measured speedup vs alternative: `1.123017`
- source report path: `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/report.json`

| mode | status | measured_total_latency_ms | total_with_preload_latency_ms | mean_request_latency_ms |
| --- | --- | --- | --- | --- |
| nocache | pass | 94293.88542601373 | 94293.88542601373 | 11786.735678251716 |
| cold_then_warm | pass | 10481.347663095221 | 10481.347663095221 | 1310.1684578869026 |
| preloaded_warm | pass | 9236.985758994706 | 11770.727820985485 | 1154.6232198743382 |
