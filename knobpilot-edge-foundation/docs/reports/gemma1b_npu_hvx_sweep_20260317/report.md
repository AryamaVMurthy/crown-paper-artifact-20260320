# Gemma1B NPU HVX Sweep

- baseline num_hvx_threads: `0`
- best num_hvx_threads: `4`
- best latency ms: `72.646`
- best speedup vs baseline: `1.021089`

| num_hvx_threads | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| 0 | pass | 74.178 | OK | docs/reports/gemma1b_npu_hvx_sweep_20260317/logs/gemma1b_npu_hvx_0.log |
| 1 | pass | 76.193 | OK | docs/reports/gemma1b_npu_hvx_sweep_20260317/logs/gemma1b_npu_hvx_1.log |
| 2 | pass | 78.43 | OK | docs/reports/gemma1b_npu_hvx_sweep_20260317/logs/gemma1b_npu_hvx_2.log |
| 4 | pass | 72.646 | OK | docs/reports/gemma1b_npu_hvx_sweep_20260317/logs/gemma1b_npu_hvx_4.log |
