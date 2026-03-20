# Gemma1B Resident-Window Scheduler

- request count: `16`
- num cpu threads: `8`
- recommended policy: `cold_then_warm`
- predicted speedup vs nocache: `14.977180`
- measured speedup vs nocache: `9.611909`
- measured speedup vs alternative: `1.056058`
- source report path: `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/report.json`

| mode | status | measured_total_latency_ms | total_with_preload_latency_ms | mean_request_latency_ms |
| --- | --- | --- | --- | --- |
| nocache | pass | 187045.04442506004 | 187045.04442506004 | 11690.315276566253 |
| cold_then_warm | pass | 19459.71911191009 | 19459.71911191009 | 1216.2324444943806 |
| preloaded_warm | pass | 18040.432776033413 | 20550.59322103625 | 1127.5270485020883 |
