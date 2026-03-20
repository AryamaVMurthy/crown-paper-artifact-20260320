# Gemma270 NPU HTP Sweep

- baseline mode: `burst`
- best mode: `burst`
- best latency ms: `52.74`
- best speedup vs baseline: `1.000000`

| mode | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| default | pass | 316.528 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_default.log |
| sustained_high_performance | pass | 64.496 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_sustained_high_performance.log |
| burst | pass | 52.74 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_burst.log |
| high_performance | pass | 63.073 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_high_performance.log |
| power_saver | pass | 123.033 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_power_saver.log |
| low_power_saver | pass | 177.037 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_low_power_saver.log |
| high_power_saver | pass | 116.799 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_high_power_saver.log |
| low_balanced | pass | 93.054 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_low_balanced.log |
| balanced | pass | 88.123 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_balanced.log |
| extreme_power_saver | pass | 261.368 | OK | docs/reports/gemma270_npu_htp_full_sweep_20260316/logs/gemma270_npu_htp_extreme_power_saver.log |
