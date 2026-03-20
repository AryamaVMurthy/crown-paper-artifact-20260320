# Gemma1B Resident-Window Scheduler

- request count: `32`
- num cpu threads: `8`
- recommended policy: `cold_then_warm`
- predicted speedup vs nocache: `15.859580`
- measured speedup vs nocache: `9.903430`
- measured speedup vs alternative: `1.028906`
- source report path: `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/report.json`

| mode | status | measured_total_latency_ms | total_with_preload_latency_ms | mean_request_latency_ms |
| --- | --- | --- | --- | --- |
| nocache | pass | 374130.4381826776 | 374130.4381826776 | 11691.576193208675 |
| cold_then_warm | pass | 37777.864869800396 | 37777.864869800396 | 1180.5582771812624 |
| preloaded_warm | pass | 36341.8207608629 | 38869.87171083456 | 1135.6818987769657 |
