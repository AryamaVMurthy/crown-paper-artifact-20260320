# Live Scheduler Streams

- status: `pass`
- policy count: `3`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `3886.727`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`696.864` measured_ms=`1289.649` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1303.088` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1293.99` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_warmset_preload

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `12544.76`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`696.864` measured_ms=`1305.029` preload_ms=`8653.873` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']` executed_preloads=`['voice-assistant-npu-small']` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1296.578` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1289.28` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_warmset_budgeted

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `12652.533`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`696.864` measured_ms=`1298.702` preload_ms=`8751.954` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']` executed_preloads=`['voice-assistant-npu-small']` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1308.096` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1293.781` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

