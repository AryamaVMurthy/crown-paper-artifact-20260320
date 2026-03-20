# Scheduler Ablation Report

- scenarios: `2`

| scenario_id | policy_id | repeat_count | pass_rate | all_step_manifests_stable | mean_total_latency_ms | latency_spread_ms | speedup_vs_cache_aware |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mixed_default | scheduler_support_cache_aware | 3 | 1.0 | True | 28521.1026 | 24.922899999997753 | 1.0 |
| mixed_default | scheduler_support_warmset_budgeted | 3 | 1.0 | True | 28555.189499999997 | 88.51870000000054 | 0.998806280028364 |
| mixed_default | scheduler_support_warmset_preload | 3 | 1.0 | True | 37729.627466666665 | 112.63739999999962 | 0.7559338513267271 |
| voice_repeat_hot | scheduler_support_cache_aware | 3 | 1.0 | True | 3894.493 | 52.164999999999964 | 1.0 |
| voice_repeat_hot | scheduler_support_warmset_budgeted | 3 | 1.0 | True | 3873.2146666666667 | 27.557999999999993 | 1.0054937139210116 |
| voice_repeat_hot | scheduler_support_warmset_preload | 3 | 1.0 | True | 12746.459 | 41.597999999999956 | 0.30553528630971155 |

