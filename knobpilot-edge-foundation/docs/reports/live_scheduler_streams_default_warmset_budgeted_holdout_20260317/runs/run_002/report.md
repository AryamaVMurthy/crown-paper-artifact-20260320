# Live Scheduler Streams

- status: `pass`
- policy count: `3`
- failing policy count: `0`
- stream length: `4`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `28536.7365`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial_with_preload` status=`pass` predicted_ms=`6794.3615` measured_ms=`11420.852383013467` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`['fastvlm.cpu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`4855.4896` measured_ms=`7861.276200012071` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`['whisper.cpu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1287.435` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`5012.6423` measured_ms=`7967.172933014808` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_warmset_preload

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `37768.3653`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial_with_preload` status=`pass` predicted_ms=`6794.3615` measured_ms=`11389.079211019849` preload_ms=`7940.126176981721` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`['fastvlm.cpu']` executed_preloads=`['vlm-one-shot-cpu-small']` skipped_preloads=`[]`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`4855.4896` measured_ms=`7925.2247939875815` preload_ms=`1308.538` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`['whisper.cpu']` executed_preloads=`['voice-assistant-hybrid-small']` skipped_preloads=`[]`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1303.225` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`5012.6423` measured_ms=`7902.17209700495` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_warmset_budgeted

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `28536.1746`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial_with_preload` status=`pass` predicted_ms=`6794.3615` measured_ms=`11425.066213001399` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`['fastvlm.cpu']` executed_preloads=`[]` skipped_preloads=`['fastvlm.cpu']`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`4855.4896` measured_ms=`7859.183499007486` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`['whisper.cpu']` executed_preloads=`[]` skipped_preloads=`['whisper.cpu', 'gemma270.npu']`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1296.155` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`5012.6423` measured_ms=`7955.7699100114405` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

