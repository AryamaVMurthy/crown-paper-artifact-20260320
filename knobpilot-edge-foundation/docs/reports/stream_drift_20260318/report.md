# Stream Drift Report

- row count: `4`
- stable manifest count: `4`
- max absolute refresh delta pct: `5.670329561249013`

| step_id | workload_id | selected_manifest_id | base_latency_ms | refresh_latency_ms | refresh_delta_ms | refresh_delta_pct | holdout_mean_latency_ms | holdout_spread_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| step-001-rag-cold | multimodal_rag | multimodal-rag-mixed-cpu | 6390.810837002485 | 6385.1437230033125 | -5.667113999172216 | -0.08867597780175092 | 11410.147512333724 | 25.61973000609214 |
| step-002-vlm-after-rag | vlm_one_shot | vlm-one-shot-cpu-small | 4968.539323002915 | 5250.271876997431 | 281.7325539945159 | 5.670329561249013 | 7879.786900331965 | 40.7219179905951 |
| step-003-voice-after-vlm | voice_assistant | voice-assistant-hybrid-small | 670.692 | 668.053 | -2.63900000000001 | -0.39347420276371425 | 1295.761 | 27.782000000000153 |
| step-004-vlm-repeat | vlm_one_shot | vlm-one-shot-cpu-small | 5108.0759939941345 | 5326.991184992949 | 218.91519099881407 | 4.285668248792804 | 7935.407177331702 | 63.46102003590204 |

