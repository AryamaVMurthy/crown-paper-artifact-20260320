# Sparse Controller Report

- full profile family count: `21`
- sparse profile family count: `3`
- reduction ratio: `7.0`
- cell count: `12`
- exact winner match count: `12`
- exact winner match rate: `1.0`
- sparse profile ids: `['doc_modeled_cache_hot', 'measured_cpu_cache_warm', 'measured_npu_vtcm_8mb']`

| scenario_id | workload_id | full_profile_id | sparse_profile_id | full_manifest_id | sparse_manifest_id | full_latency_ms | sparse_latency_ms | latency_ratio_full_over_sparse | winner_preserved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nominal | multimodal_rag | measured_cpu_cache_warm | measured_cpu_cache_warm | multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32 | multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32 | 2839.828886 | 2839.828886 | 1.0 | True |
| nominal | vlm_one_shot | measured_cpu_cache_warm | measured_cpu_cache_warm | vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1 | vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1 | 2349.30475 | 2349.30475 | 1.0 | True |
| nominal | voice_assistant | measured_cpu_cache_warm | measured_cpu_cache_warm | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32 | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32 | 357.57315 | 357.57315 | 1.0 | True |
| queue_backlog | multimodal_rag | measured_cpu_cache_warm | measured_cpu_cache_warm | multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32 | multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32 | 2879.214629 | 2879.214629 | 1.0 | True |
| queue_backlog | vlm_one_shot | measured_cpu_cache_warm | measured_cpu_cache_warm | vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1 | vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1 | 2358.997621 | 2358.997621 | 1.0 | True |
| queue_backlog | voice_assistant | measured_cpu_cache_warm | measured_cpu_cache_warm | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32 | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32 | 387.266022 | 387.266022 | 1.0 | True |
| thermal_pressure | multimodal_rag | measured_cpu_cache_warm | measured_cpu_cache_warm | multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32 | multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32 | 2883.153204 | 2883.153204 | 1.0 | True |
| thermal_pressure | vlm_one_shot | measured_cpu_cache_warm | measured_cpu_cache_warm | vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1 | vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1 | 2359.966908 | 2359.966908 | 1.0 | True |
| thermal_pressure | voice_assistant | measured_cpu_cache_warm | measured_cpu_cache_warm | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32 | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32 | 390.235309 | 390.235309 | 1.0 | True |
| warm_cache | multimodal_rag | measured_cpu_cache_warm | measured_cpu_cache_warm | multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma270.npu@gemma.greedy.ctx1024.out32 | multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma270.npu@gemma.greedy.ctx1024.out32 | 733.522542 | 733.522542 | 1.0 | True |
| warm_cache | vlm_one_shot | measured_npu_vtcm_8mb | measured_npu_vtcm_8mb | vlm_one_shot__fastvlm.npu@fastvlm.img512.tokens96.frames1 | vlm_one_shot__fastvlm.npu@fastvlm.img512.tokens96.frames1 | 235.823627 | 235.823627 | 1.0 | True |
| warm_cache | voice_assistant | measured_cpu_cache_warm | measured_cpu_cache_warm | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma270.npu@gemma.greedy.ctx1024.out32 | voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma270.npu@gemma.greedy.ctx1024.out32 | 342.65015 | 342.65015 | 1.0 | True |
