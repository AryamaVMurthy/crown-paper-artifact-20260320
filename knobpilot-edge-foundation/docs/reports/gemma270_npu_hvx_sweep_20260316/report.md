# Gemma270 NPU HVX Sweep

- baseline num_hvx_threads: `0`
- best num_hvx_threads: `2`
- best latency ms: `51.324`
- best speedup vs baseline: `1.001286`

| num_hvx_threads | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| 0 | pass | 51.39 | OK | docs/reports/gemma270_npu_hvx_sweep_20260316/logs/gemma270_npu_hvx_0.log |
| 1 | pass | 54.066 | OK | docs/reports/gemma270_npu_hvx_sweep_20260316/logs/gemma270_npu_hvx_1.log |
| 2 | pass | 51.324 | OK | docs/reports/gemma270_npu_hvx_sweep_20260316/logs/gemma270_npu_hvx_2.log |
| 4 | pass | 53.508 | OK | docs/reports/gemma270_npu_hvx_sweep_20260316/logs/gemma270_npu_hvx_4.log |
