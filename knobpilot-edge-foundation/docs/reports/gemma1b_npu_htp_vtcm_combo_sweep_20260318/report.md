# Gemma1B NPU HTP+VTCM Combo Sweep

- baseline mode: `burst`
- baseline VTCM size MB: `0`
- best mode: `burst`
- best VTCM size MB: `0`
- best latency ms: `59.531`
- best speedup vs baseline: `1.000000`

| mode | vtcm_size_mb | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- | --- |
| burst | 0 | pass | 59.531 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_burst_0mb.log |
| burst | 2 | pass | 67.402 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_burst_2mb.log |
| burst | 4 | pass | 62.363 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_burst_4mb.log |
| burst | 8 | pass | 61.463 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_burst_8mb.log |
| balanced | 0 | pass | 102.041 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_balanced_0mb.log |
| balanced | 2 | pass | 101.944 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_balanced_2mb.log |
| balanced | 4 | pass | 101.655 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_balanced_4mb.log |
| balanced | 8 | pass | 101.312 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_balanced_8mb.log |
| sustained_high_performance | 0 | pass | 81.437 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_sustained_high_performance_0mb.log |
| sustained_high_performance | 2 | pass | 82.145 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_sustained_high_performance_2mb.log |
| sustained_high_performance | 4 | pass | 80.037 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_sustained_high_performance_4mb.log |
| sustained_high_performance | 8 | pass | 81.604 | OK | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/logs/gemma1b_npu_sustained_high_performance_8mb.log |
