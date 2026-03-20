# Gemma1B Large Workload Inventory

## Summary

| workload_id | gemma1b_manifest_count | multi_model_manifest_count | backend_patterns | response_stage_ids | sources |
| --- | --- | --- | --- | --- | --- |
| multimodal_rag | 1 | 1 | cpu -> cpu -> npu | gemma1b.npu | docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.json |
| voice_assistant | 1 | 1 | cpu -> npu | gemma1b.npu | docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.json |

## Detailed Manifests

| workload_id | manifest_id | stage_count | backend_pattern | response_stage_id | report_path |
| --- | --- | --- | --- | --- | --- |
| multimodal_rag | `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out128` | 3 | cpu -> cpu -> npu | `gemma1b.npu` | docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.json |
| voice_assistant | `voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam2.ctx1024.out128` | 2 | cpu -> npu | `gemma1b.npu` | docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.json |
