# Live Scheduler Streams

- status: `pass`
- policy count: `2`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `3894.156`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`696.864` measured_ms=`1291.977` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`676.864` measured_ms=`1303.27` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1298.909` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]`

## scheduler_support_warmset_preload

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `21245.844`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`696.864` measured_ms=`1304.125` preload_ms=`8564.967` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`676.864` measured_ms=`1299.471` preload_ms=`8791.06` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`['whisper.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`1286.221` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]`

