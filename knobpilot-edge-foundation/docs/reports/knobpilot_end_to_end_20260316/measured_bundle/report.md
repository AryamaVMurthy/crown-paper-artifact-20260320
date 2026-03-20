# KnobPilot Measured Bundle

## Coverage

- calibration samples: 16
- FastVLM variant observations: 6
- open problems: 5
- simulator verification status: calibrated_variant_holdout
- simulator latency MAPE: 0.5992710494498685
- simulator variant latency MAPE: 0.1744963212824348
- simulator top-3 variant recall: 1.0
- stage verification rows: 10

## Default Workloads

- vlm_one_shot: fastvlm.npu@fastvlm.img512.tokens96.frames1
- voice_assistant: whisper.cpu@whisper.chunk1.overlap_small, gemma270.npu@gemma.greedy.ctx1024.out32
- multimodal_rag: fastvlm.npu@fastvlm.img512.tokens96.frames1, embeddinggemma.gpu@embedding.topk8.rerank4.chunk256, gemma270.npu@gemma.greedy.ctx1024.out32

## Workload Comparisons

- vlm_one_shot: vlm-one-shot-cpu-small -> vlm-one-shot-cpu-small speedup 1.000x, quality delta 0.0000, memory delta 0.0000 MB
- voice_assistant: voice-assistant-cpu-small -> voice-assistant-hybrid-small speedup 1.672x, quality delta 0.0000, memory delta 0.0000 MB
- multimodal_rag: multimodal-rag-mixed-gpu -> multimodal-rag-mixed-cpu speedup 1.249x, quality delta 0.0000, memory delta 0.0000 MB

## Scored Workloads

- vlm_one_shot: selected vlm-one-shot-cpu-small score=-159.3365 latency=4847.4896 ms
- voice_assistant: selected voice-assistant-hybrid-small score=46.3868 latency=680.8640 ms
- multimodal_rag: selected multimodal-rag-mixed-cpu score=-268.0901 latency=6770.3615 ms
