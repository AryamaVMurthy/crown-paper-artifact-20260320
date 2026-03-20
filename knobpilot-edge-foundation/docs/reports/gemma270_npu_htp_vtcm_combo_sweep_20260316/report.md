# Gemma270 NPU HTP+VTCM Combo Sweep

- baseline mode: `default`
- baseline VTCM size MB: `0`
- best mode: `burst`
- best VTCM size MB: `0`
- best latency ms: `49.459`
- best speedup vs baseline: `6.301826`

| mode | vtcm_size_mb | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- | --- |
| default | 0 | pass | 311.682 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_default_0mb.log |
| default | 2 | pass | 262.608 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_default_2mb.log |
| default | 4 | pass | 277.594 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_default_4mb.log |
| default | 8 | pass | 264.47 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_default_8mb.log |
| sustained_high_performance | 0 | pass | 65.622 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_sustained_high_performance_0mb.log |
| sustained_high_performance | 2 | pass | 61.104 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_sustained_high_performance_2mb.log |
| sustained_high_performance | 4 | pass | 68.541 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_sustained_high_performance_4mb.log |
| sustained_high_performance | 8 | pass | 66.681 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_sustained_high_performance_8mb.log |
| burst | 0 | pass | 49.459 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_burst_0mb.log |
| burst | 2 | pass | 49.82 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_burst_2mb.log |
| burst | 4 | pass | 51.477 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_burst_4mb.log |
| burst | 8 | pass | 49.85 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_burst_8mb.log |
| high_performance | 0 | pass | 61.324 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_high_performance_0mb.log |
| high_performance | 2 | pass | 64.486 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_high_performance_2mb.log |
| high_performance | 4 | pass | 66.17 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_high_performance_4mb.log |
| high_performance | 8 | pass | 67.223 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_high_performance_8mb.log |
| balanced | 0 | pass | 86.991 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_balanced_0mb.log |
| balanced | 2 | pass | 88.464 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_balanced_2mb.log |
| balanced | 4 | pass | 91.987 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_balanced_4mb.log |
| balanced | 8 | pass | 91.004 | OK | docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/logs/gemma270_npu_balanced_8mb.log |
