# Gemma1B Resident-Window Scheduler

- request count: `16`
- num cpu threads: `8`
- recommended policy: `cold_then_warm`
- predicted speedup vs nocache: `14.977180`
- measured speedup vs nocache: `9.591992`
- measured speedup vs alternative: `1.053677`
- source report path: `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/report.json`

| mode | status | measured_total_latency_ms | total_with_preload_latency_ms | mean_request_latency_ms |
| --- | --- | --- | --- | --- |
| nocache | pass | 187087.25027512992 | 187087.25027512992 | 11692.95314219562 |
| cold_then_warm | pass | 19504.524337942712 | 19504.524337942712 | 1219.0327711214195 |
| preloaded_warm | pass | 18037.44336409727 | 20551.475147076417 | 1127.3402102560794 |
