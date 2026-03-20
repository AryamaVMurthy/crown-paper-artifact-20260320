# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `3092.528`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`696.864` measured_ms=`647.428` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1278.667` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1166.433` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

