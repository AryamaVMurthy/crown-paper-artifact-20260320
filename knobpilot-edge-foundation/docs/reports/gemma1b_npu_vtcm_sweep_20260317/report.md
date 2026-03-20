# Gemma1B NPU VTCM Sweep

- baseline VTCM size MB: `0`
- best VTCM size MB: `8`
- best latency ms: `72.496`
- best speedup vs baseline: `1.285257`

| vtcm_size_mb | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| 0 | pass | 93.176 | OK | docs/reports/gemma1b_npu_vtcm_sweep_20260317/logs/gemma1b_npu_vtcm_0mb.log |
| 2 | pass | 75.623 | OK | docs/reports/gemma1b_npu_vtcm_sweep_20260317/logs/gemma1b_npu_vtcm_2mb.log |
| 4 | pass | 81.136 | OK | docs/reports/gemma1b_npu_vtcm_sweep_20260317/logs/gemma1b_npu_vtcm_4mb.log |
| 8 | pass | 72.496 | OK | docs/reports/gemma1b_npu_vtcm_sweep_20260317/logs/gemma1b_npu_vtcm_8mb.log |
