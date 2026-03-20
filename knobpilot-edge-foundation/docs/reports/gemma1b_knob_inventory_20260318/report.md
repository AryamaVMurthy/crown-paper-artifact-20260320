# Gemma1B Knob Inventory

## Summary

| category | status | best_speedup_vs_baseline | best_latency_ms | report_path |
| --- | --- | --- | --- | --- |
| cpu_threads | pass | 3.7462117427343498 | 1699.426631006645 | docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json |
| cpu_cache | pass | 8.389624474865569 | 1428.670499008149 | docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json |
| npu_cache | pass | 1.043865617001976 | 61.734 | docs/reports/gemma1b_npu_cache_sweep_20260317/report.json |
| npu_vtcm | pass | 1.2852571176340766 | 72.496 | docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json |
| npu_hvx | pass | 1.0210885664730336 | 72.646 | docs/reports/gemma1b_npu_hvx_sweep_20260317/report.json |
| npu_htp | pass | 1.0 | 59.176 | docs/reports/gemma1b_npu_htp_sweep_20260318/report.json |
| npu_htp_vtcm_combo | pass | 1.0 | 59.531 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |

## Detailed Rows

| category | knob_name | knob_value | status | latency_ms | report_path |
| --- | --- | --- | --- | --- | --- |
| cpu_threads | thread_count | 1 | pass | 6366.412000992568 | docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json |
| cpu_threads | thread_count | 2 | pass | 1948.1751290149987 | docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json |
| cpu_threads | thread_count | 4 | pass | 1707.8573379840236 | docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json |
| cpu_threads | thread_count | 8 | pass | 1699.426631006645 | docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json |
| cpu_cache | cache_state | nocache | pass | 11986.00898499717 | docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json |
| cpu_cache | cache_state | cold_cache | pass | 2777.649105992168 | docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json |
| cpu_cache | cache_state | warm_cache | pass | 1428.670499008149 | docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json |
| npu_cache | cache_state | nocache | pass | 64.442 | docs/reports/gemma1b_npu_cache_sweep_20260317/report.json |
| npu_cache | cache_state | cold_cache | pass | 63.181 | docs/reports/gemma1b_npu_cache_sweep_20260317/report.json |
| npu_cache | cache_state | warm_cache | pass | 61.734 | docs/reports/gemma1b_npu_cache_sweep_20260317/report.json |
| npu_vtcm | vtcm_size_mb | 0 | pass | 93.176 | docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json |
| npu_vtcm | vtcm_size_mb | 2 | pass | 75.623 | docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json |
| npu_vtcm | vtcm_size_mb | 4 | pass | 81.136 | docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json |
| npu_vtcm | vtcm_size_mb | 8 | pass | 72.496 | docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json |
| npu_hvx | num_hvx_threads | 0 | pass | 74.178 | docs/reports/gemma1b_npu_hvx_sweep_20260317/report.json |
| npu_hvx | num_hvx_threads | 1 | pass | 76.193 | docs/reports/gemma1b_npu_hvx_sweep_20260317/report.json |
| npu_hvx | num_hvx_threads | 2 | pass | 78.43 | docs/reports/gemma1b_npu_hvx_sweep_20260317/report.json |
| npu_hvx | num_hvx_threads | 4 | pass | 72.646 | docs/reports/gemma1b_npu_hvx_sweep_20260317/report.json |
| npu_htp | mode | burst | pass | 59.176 | docs/reports/gemma1b_npu_htp_sweep_20260318/report.json |
| npu_htp | mode | balanced | pass | 101.708 | docs/reports/gemma1b_npu_htp_sweep_20260318/report.json |
| npu_htp | mode | sustained_high_performance | pass | 77.28 | docs/reports/gemma1b_npu_htp_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 0 | pass | 59.531 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 2 | pass | 67.402 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 4 | pass | 62.363 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 8 | pass | 61.463 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 0 | pass | 102.041 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 2 | pass | 101.944 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 4 | pass | 101.655 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 8 | pass | 101.312 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 0 | pass | 81.437 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 2 | pass | 82.145 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 4 | pass | 80.037 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
| npu_htp_vtcm_combo | vtcm_size_mb | 8 | pass | 81.604 | docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json |
