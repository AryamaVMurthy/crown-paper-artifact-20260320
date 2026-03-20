# Mixed Stream Pressure Report

- repeat count: `3`
- reference policy: `scheduler_support_cache_aware`
- reference steps all stable: `True`

## Policy summary

| policy_id | pass_rate | all_step_manifests_stable | total_mean_latency_ms | total_latency_spread_ms |
| --- | --- | --- | --- | --- |
| scheduler_support_cache_aware | 1.0 | True | 28521.1026 | 24.922899999997753 |
| scheduler_support_warmset_budgeted | 1.0 | True | 28555.189499999997 | 88.51870000000054 |
| scheduler_support_warmset_preload | 1.0 | True | 37729.627466666665 | 112.63739999999962 |

## Reference policy steps

| workload_id | step_id | selected_manifest_id | repeat_count | mean_latency_ms | latency_spread_ms |
| --- | --- | --- | --- | --- | --- |
| multimodal_rag | step-001-rag-cold | multimodal-rag-mixed-cpu | 3 | 11410.147512333724 | 25.61973000609214 |
| vlm_one_shot | step-002-vlm-after-rag | vlm-one-shot-cpu-small | 3 | 7879.786900331965 | 40.7219179905951 |
| voice_assistant | step-003-voice-after-vlm | voice-assistant-hybrid-small | 3 | 1295.761 | 27.782000000000153 |
| vlm_one_shot | step-004-vlm-repeat | vlm-one-shot-cpu-small | 3 | 7935.407177331702 | 63.46102003590204 |

