# Gemma1B CPU Thread Sweep

- baseline thread count: `1`
- best thread count: `8`
- best latency ms: `1699.426631006645`
- best speedup vs baseline: `3.746212`

| thread_count | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| 1 | pass | 6366.412000992568 | OK. | docs/reports/gemma1b_cpu_thread_sweep_20260317/logs/gemma1b_cpu_threads_1.log |
| 2 | pass | 1948.1751290149987 | OK. | docs/reports/gemma1b_cpu_thread_sweep_20260317/logs/gemma1b_cpu_threads_2.log |
| 4 | pass | 1707.8573379840236 | OK. | docs/reports/gemma1b_cpu_thread_sweep_20260317/logs/gemma1b_cpu_threads_4.log |
| 8 | pass | 1699.426631006645 | OK. | docs/reports/gemma1b_cpu_thread_sweep_20260317/logs/gemma1b_cpu_threads_8.log |
