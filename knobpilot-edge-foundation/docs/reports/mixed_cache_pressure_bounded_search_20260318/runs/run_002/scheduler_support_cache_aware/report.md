# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `5`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `18483.8769`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`resident_set` status=`pass` predicted_ms=`4855.4896` measured_ms=`5450.481341977138` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`pass` predicted_ms=`696.864` measured_ms=`667.358` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-rag-after-voice` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`resident_set` status=`pass` predicted_ms=`6774.3615` measured_ms=`6265.084140967277` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu', 'gemma270.npu']` hot_after=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`resident_set` status=`pass` predicted_ms=`5012.6423` measured_ms=`5428.372409020085` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` hot_after=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-005-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`pass` predicted_ms=`676.864` measured_ms=`672.581` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` hot_after=`['fastvlm.cpu', 'gemma270.npu', 'fastvlm.npu', 'embeddinggemma.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

