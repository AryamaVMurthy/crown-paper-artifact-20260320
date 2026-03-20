# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `5`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `23770.0232`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`6625.908615998924` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`696.864` measured_ms=`795.679` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-rag-after-voice` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`pass` predicted_ms=`6774.3615` measured_ms=`7831.871401978482` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu', 'gemma270.npu']` hot_after=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`5012.6423` measured_ms=`7476.512199034914` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` hot_after=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-005-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1040.052` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` hot_after=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

