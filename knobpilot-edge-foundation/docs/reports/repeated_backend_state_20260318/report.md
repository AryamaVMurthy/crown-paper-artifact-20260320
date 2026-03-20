# Repeated Backend-State Closure Report

- repeated regions: `6`

| workload_id | state_regime | winner_backend_family | winner_manifest_id | repeat_count | mean_latency_ms | p50_latency_ms | p95_latency_ms | spread_ms | evidence_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vlm_one_shot | warm_cache | cpu | vlm-one-shot-cpu-small | 3 | 4942.890954000177 | 4971.008945998619 | 5031.548895011656 | 218.88719602429774 | repeated direct warm-state study |
| vlm_one_shot | true_reset | npu_only | vlm-one-shot-npu-small | 5 | 5637.013664803817 | 5643.360553003731 | 5666.595961202984 | 72.61645399557892 | repeated direct true-reset study |
| voice_assistant | warm_cache | heterogeneous_cpu_npu | voice-assistant-hybrid-small | 3 | 664.9689999999999 | 661.064 | 675.2992999999999 | 19.918999999999983 | repeated direct warm-state study |
| voice_assistant | true_reset | heterogeneous_cpu_npu | voice-assistant-hybrid-small | 8 | 674.421375 | 675.0809999999999 | 685.2101499999999 | 25.676999999999907 | reset-heavy live stream closure |
| multimodal_rag | warm_cache | heterogeneous_npu_cpu_npu | multimodal-rag-mixed-cpu | 10 | 6405.668266132671 | 6405.980907340095 | 6422.790990009484 | 40.348835995887384 | repeated hot-stream closure |
| multimodal_rag | true_reset | heterogeneous_npu_cpu_npu | multimodal-rag-mixed-cpu | 10 | 6265.262130832135 | 6271.208464669052 | 6280.954640288992 | 50.34993468479479 | reset-heavy live stream closure |

## Coverage gaps


