# Heterogeneous Stage Ownership Report

- row count: `7`

## Best per workload

### multimodal_rag

- best manifest: `multimodal-rag-mixed-cpu`
- best measured latency ms: `6506.124271004319`
- backend pattern: `npu->cpu->npu`
- ownership class: `heterogeneous`

### vlm_one_shot

- best manifest: `vlm-one-shot-cpu-small`
- best measured latency ms: `4847.489641993889`
- backend pattern: `cpu`
- ownership class: `homogeneous`

### voice_assistant

- best manifest: `voice-assistant-hybrid-small`
- best measured latency ms: `644.907`
- backend pattern: `cpu->npu`
- ownership class: `heterogeneous`

| workload_id | manifest_id | policy | ownership_class | backend_pattern | measured_latency_ms | predicted_transfer_mb | selected_by_scheduler | measured_best |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| voice_assistant | voice-assistant-cpu-small | static_cpu | homogeneous | cpu->cpu | 1474.343402989325 | 4.0 | False | False |
| voice_assistant | voice-assistant-hybrid-small | support_aware | heterogeneous | cpu->npu | 644.907 | 4.0 | True | True |
| voice_assistant | voice-assistant-npu-small | latency_first | homogeneous | npu->npu | 4765.487 | 4.0 | False | False |
| multimodal_rag | multimodal-rag-mixed-gpu | support_aware | heterogeneous | npu->gpu->npu | 8248.27671700191 | 38.5 | False | False |
| multimodal_rag | multimodal-rag-mixed-cpu | fallback_retrieval_cpu | heterogeneous | npu->cpu->npu | 6506.124271004319 | 38.5 | True | True |
| vlm_one_shot | vlm-one-shot-cpu-small | static_cpu | homogeneous | cpu | 4847.489641993889 | 26.0 | True | True |
| vlm_one_shot | vlm-one-shot-npu-small | support_aware | homogeneous | npu | 5803.170202998444 | 26.0 | False | False |

