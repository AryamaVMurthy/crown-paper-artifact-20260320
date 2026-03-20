# Backend Win-Region Report

- row count: `6`

| workload_id | state_regime | winner_backend_family | winner_manifest_id | ownership_class | headline_speedup | evidence_note |
| --- | --- | --- | --- | --- | --- | --- |
| vlm_one_shot | cold_cache | cpu | vlm-one-shot-cpu-small | homogeneous | 1.0 | retained live baseline suite |
| voice_assistant | cold_cache | heterogeneous_cpu_npu | voice-assistant-hybrid-small | heterogeneous | 2.28613335409497 | retained live baseline suite |
| multimodal_rag | cold_cache | heterogeneous_npu_cpu_npu | multimodal-rag-mixed-cpu | heterogeneous | 1.267771160437528 | retained live baseline suite |
| vlm_one_shot | warm_cache | npu_only | vlm-one-shot-npu-small | homogeneous | 1.001867443390081 | FastVLM warm-state study |
| vlm_one_shot | true_reset | npu_only | vlm-one-shot-npu-small | homogeneous | 1.0 | FastVLM true-reset study |
| gemma1b_cpu_resident_window | warm_resident | cpu | gemma1b.cpu.resident_window | homogeneous | 16.050009211767804 | Resident-window optimization surface; best at 64 requests with 8 CPU threads |

