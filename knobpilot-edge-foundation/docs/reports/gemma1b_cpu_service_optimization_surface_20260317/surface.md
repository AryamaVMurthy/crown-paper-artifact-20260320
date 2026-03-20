# Gemma1B CPU Cache-Resident Service Optimization Surface

- row count: `8`
- best request count: `64`
- best num cpu threads: `8`
- best preload-inclusive speedup: `16.050009`

| request_count | num_cpu_threads | cold_then_warm_speedup | preloaded_measured_speedup | preloaded_including_preload_speedup | report_path |
| --- | --- | --- | --- | --- | --- |
| 4 | None | 10.996653 | 16.611694 | 9.503230 | docs/reports/gemma1b_cpu_cache_resident_service_20260317/report.json |
| 8 | 8 | 13.584560 | 16.911356 | 12.245086 | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/report.json |
| 12 | 8 | 14.443942 | 16.941388 | 13.511967 | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req12_20260317/report.json |
| 16 | 8 | 14.977180 | 16.931517 | 14.225669 | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/report.json |
| 24 | 8 | 15.542073 | 16.825929 | 14.925194 | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req24_20260317/report.json |
| 32 | 8 | 15.859580 | 16.845697 | 15.376625 | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/report.json |
| 48 | 8 | 16.146297 | 16.884352 | 15.887161 | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/report.json |
| 64 | 8 | 16.227839 | 16.811600 | 16.050009 | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/report.json |
