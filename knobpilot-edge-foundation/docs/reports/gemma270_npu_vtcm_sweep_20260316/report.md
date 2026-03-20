# Gemma270 NPU VTCM Sweep

- baseline VTCM size MB: `0`
- best VTCM size MB: `8`
- best latency ms: `49.656`
- best speedup vs baseline: `1.093705`

| vtcm_size_mb | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| 0 | pass | 54.309 | OK | docs/reports/gemma270_npu_vtcm_sweep_20260316/logs/gemma270_npu_vtcm_0mb.log |
| 2 | pass | 50.23 | OK | docs/reports/gemma270_npu_vtcm_sweep_20260316/logs/gemma270_npu_vtcm_2mb.log |
| 4 | pass | 51.908 | OK | docs/reports/gemma270_npu_vtcm_sweep_20260316/logs/gemma270_npu_vtcm_4mb.log |
| 8 | pass | 49.656 | OK | docs/reports/gemma270_npu_vtcm_sweep_20260316/logs/gemma270_npu_vtcm_8mb.log |
