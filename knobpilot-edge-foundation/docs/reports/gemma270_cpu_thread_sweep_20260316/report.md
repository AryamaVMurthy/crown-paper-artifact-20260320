# Gemma270 CPU Thread Sweep

- status: `pass`
- baseline thread count: `1`
- best thread count: `8`
- best latency ms: `702.894488000311`
- best speedup vs baseline: `1.171504`

| thread_count | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| 1 | pass | 823.4439130028477 | OK. | docs/reports/gemma270_cpu_thread_sweep_20260316/logs/gemma270_cpu_threads_1.log |
| 2 | pass | 757.1442070038756 | OK. | docs/reports/gemma270_cpu_thread_sweep_20260316/logs/gemma270_cpu_threads_2.log |
| 4 | pass | 745.4454910039203 | OK. | docs/reports/gemma270_cpu_thread_sweep_20260316/logs/gemma270_cpu_threads_4.log |
| 8 | pass | 702.894488000311 | OK. | docs/reports/gemma270_cpu_thread_sweep_20260316/logs/gemma270_cpu_threads_8.log |
