# FastVLM Budget Frontier Report

- baseline budget: `96`
- sample count: `50`
- budgets evaluated: `[96, 160, 256]`
- dominant budget: `96`
- adaptive escalation supported: `False`
- rejection reason: `Higher budgets were slower and less accurate on the same live 50-case subset, so bounded adaptive escalation is not supported by retained device evidence.`

| budget | sample_count | accuracy | mean_latency_ms | speedup_vs_96 | accuracy_delta_vs_96 | fixed_vs_96 | regressed_vs_96 | same_correct_vs_96 | same_wrong_vs_96 | dominates_96 | source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | 50 | 0.64 | 157.641844 | 1.0 | 0.0 | 0 | 0 | 32 | 18 | True | docs/reports/fastvlm_live_device_gqa_benchmark_20260316/report.json |
| 160 | 50 | 0.5 | 193.612 | 0.814215 | -0.14 | 1 | 21 | 11 | 17 | False | docs/reports/fastvlm_gqa_budget160_20260318/gqa_quick500_20260318_050502 |
| 256 | 50 | 0.28 | 288.006 | 0.547356 | -0.36 | 0 | 29 | 3 | 18 | False | docs/reports/fastvlm_gqa_budget256_20260318/gqa_quick500_20260318_051117 |
