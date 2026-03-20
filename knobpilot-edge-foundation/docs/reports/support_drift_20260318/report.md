# Support Drift Report

- lane count: `6`
- observable cache supported count: `5`
- accepted but opaque count: `1`
- explicit failure count: `0`
- silent invalid config detected: `True`
- headline case: `fastvlm_npu`

| lane_id | summary_status | best_cache_state | best_speedup_vs_baseline | warm_vs_cold_speedup | classification | interpretation | report_path |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fastvlm_cpu | pass | warm_cache | 1.332956 | 1.115323 | observable_cache_supported | runtime accepted cache configuration and emitted both build/load markers | docs/reports/fastvlm_cpu_cache_sweep_20260317/report.json |
| fastvlm_npu | fail | cold_cache | 1.008676 | 0.996946 | accepted_but_opaque | runtime accepted cache_dir but emitted neither cache-build nor cache-load markers | docs/reports/fastvlm_npu_cache_sweep_20260317/report.json |
| gemma1b_cpu | pass | warm_cache | 8.389624 | 1.94422 | observable_cache_supported | runtime accepted cache configuration and emitted both build/load markers | docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json |
| gemma1b_npu | pass | warm_cache | 1.043866 | 1.023439 | observable_cache_supported | runtime accepted cache configuration and emitted both build/load markers | docs/reports/gemma1b_npu_cache_sweep_20260317/report.json |
| gemma270_cpu | pass | warm_cache | 2.063372 | 1.372275 | observable_cache_supported | runtime accepted cache configuration and emitted both build/load markers | docs/reports/gemma270_cpu_cache_sweep_20260316/report.json |
| gemma270_npu | pass | nocache | 1.0 | 1.035907 | observable_cache_supported | runtime accepted cache configuration and emitted both build/load markers | docs/reports/gemma270_npu_cache_sweep_20260316/report.json |
