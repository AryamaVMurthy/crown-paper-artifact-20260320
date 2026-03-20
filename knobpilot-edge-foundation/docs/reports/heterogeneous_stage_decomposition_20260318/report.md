# Live Heterogeneous Stage Decomposition

- row count: `6`

## multimodal_rag

- best manifest: `multimodal-rag-mixed-cpu`
- best total latency ms: `6423.993919985694`
- backend pattern: `npu->cpu->npu`
- ownership class: `heterogeneous`

## vlm_one_shot

- best manifest: `vlm-one-shot-cpu-small`
- best total latency ms: `4958.310922986129`
- backend pattern: `cpu`
- ownership class: `homogeneous`

## voice_assistant

- best manifest: `voice-assistant-hybrid-small`
- best total latency ms: `660.424`
- backend pattern: `cpu->npu`
- ownership class: `heterogeneous`

| workload_id | manifest_id | backend_pattern | ownership_class | primary_latency_ms | validation_latency_ms | validation_share_pct | total_latency_ms | predicted_transfer_mb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vlm_one_shot | vlm-one-shot-cpu-small | cpu | homogeneous | 4958.310922986129 | 104.155 | 2.0573965649246975 | 4958.310922986129 | 26.0 |
| vlm_one_shot | vlm-one-shot-npu-small | npu | homogeneous | 5817.78421899071 | 99.543 | 1.682229092900808 | 5817.78421899071 | 26.0 |
| voice_assistant | voice-assistant-cpu-small | cpu->cpu | homogeneous | 1487.2722299969755 | 754.139115975704 | 33.64572582050703 | 1487.2722299969755 | 4.0 |
| voice_assistant | voice-assistant-hybrid-small | cpu->npu | heterogeneous | 660.424 | 49.419 | 6.961962011317995 | 660.424 | 4.0 |
| multimodal_rag | multimodal-rag-mixed-gpu | npu->gpu->npu | heterogeneous | 8226.392595986417 | 106.106 | 1.2733995544998824 | 8226.392595986417 | 38.5 |
| multimodal_rag | multimodal-rag-mixed-cpu | npu->cpu->npu | heterogeneous | 6423.993919985694 | 102.316 | 1.5677465712542238 | 6423.993919985694 | 38.5 |

