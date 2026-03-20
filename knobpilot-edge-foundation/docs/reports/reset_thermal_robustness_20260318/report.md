# Reset And Thermal Robustness Report

- row count: `12`
- direct live flips from cold-cache baseline: `1`
- modeled warm-cache headroom flips from cold-cache baseline: `1`
- conclusion: Direct live warm-state does not universally flip retained winners, but true reset and profile-modeled warm-cache headroom can shift the best backend family for VLM.

| workload_id | evidence_class | state_regime | winner_backend_family | winner_id | winner_latency_ms | headline_speedup | interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| vlm_one_shot | direct_live | cold_cache | cpu | vlm-one-shot-cpu-small | 4847.489641993889 | 1.0 | retained bounded live baseline winner |
| voice_assistant | direct_live | cold_cache | heterogeneous_cpu_npu | voice-assistant-hybrid-small | 644.907 | 2.28613335409497 | retained bounded live baseline winner |
| multimodal_rag | direct_live | cold_cache | heterogeneous_npu_cpu_npu | multimodal-rag-mixed-cpu | 6506.124271004319 | 1.267771160437528 | retained bounded live baseline winner |
| vlm_one_shot | direct_live | warm_cache | cpu | vlm-one-shot-cpu-small | 5004.642251005862 | 0.9629835896901878 | direct isolated warm-state winner among retained VLM manifests |
| vlm_one_shot | direct_live | true_reset | npu_only | vlm-one-shot-npu-small | 5637.013664803817 | 1.0 | direct repeated reset winner among retained VLM manifests |
| voice_assistant | direct_live | warm_cache | heterogeneous_cpu_npu | voice-assistant-hybrid-small | 666.9214999999999 | 0.9912171072607496 | voice winner remains unchanged under isolated warm-state study |
| multimodal_rag | modeled_profile | thermal_pressure | heterogeneous_npu_cpu_npu | multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out128 | 2883.153204 | 2.194209845395368 | profile-search thermal-pressure winner |
| vlm_one_shot | modeled_profile | thermal_pressure | cpu | vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1 | 2359.966908 | 2.063372001316215 | profile-search thermal-pressure winner |
| voice_assistant | modeled_profile | thermal_pressure | heterogeneous_cpu_npu | voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam2.ctx1024.out128 | 390.235309 | 3.0300337609890655 | profile-search thermal-pressure winner |
| multimodal_rag | modeled_profile | warm_cache_headroom | heterogeneous_npu_cpu_npu | multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma270.npu@gemma.beam4.ctx1024.out128 | 733.522542 | 8.534493198983379 | profile-search warm-cache headroom winner |
| vlm_one_shot | modeled_profile | warm_cache_headroom | npu_only | vlm_one_shot__fastvlm.npu@fastvlm.img512.tokens96.frames1 | 251.473371 | 19.276353685973373 | profile-search warm-cache headroom winner |
| voice_assistant | modeled_profile | warm_cache_headroom | heterogeneous_cpu_npu | voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma270.npu@gemma.beam2.ctx1024.out128 | 342.65015 | 3.32241547537627 | profile-search warm-cache headroom winner |

