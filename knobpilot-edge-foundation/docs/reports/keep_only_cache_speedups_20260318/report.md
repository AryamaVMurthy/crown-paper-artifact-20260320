# Keep-Only Cache Speedups

- promotion threshold: `1.1`
- kept count: `6`
- top signal id: `gemma1b_cpu_best_preload_window_vs_nocache`
- top speedup: `16.050009`

| category | signal_id | speedup | source_path | note |
| --- | --- | --- | --- | --- |
| service_window | gemma1b_cpu_best_preload_window_vs_nocache | 16.050009 | docs/reports/gemma1b_cpu_service_optimization_surface_20260317/surface.json | Best measured Gemma1B CPU resident service window across request-count tuning; best_request_count=64, best_num_cpu_threads=8. |
| service_window | gemma1b_cpu_cold_then_warm_vs_nocache | 11.02339 | docs/reports/gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json | Repeated Gemma1B CPU requests with preserved cache state. |
| service_window | gemma1b_cpu_preloaded_warm_vs_nocache_including_preload | 9.483848 | docs/reports/gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json | Repeated Gemma1B CPU requests with one explicit preload included in cost. |
| cpu_cache | cpu_cache_best_point | 8.389624 | docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json | cpu_cache best measured point with latency_ms=1428.670499008149. |
| cpu_threads | cpu_threads_best_point | 3.746212 | docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json | cpu_threads best measured point with latency_ms=1699.426631006645. |
| npu_vtcm | npu_vtcm_best_point | 1.285257 | docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json | npu_vtcm best measured point with latency_ms=72.496. |
