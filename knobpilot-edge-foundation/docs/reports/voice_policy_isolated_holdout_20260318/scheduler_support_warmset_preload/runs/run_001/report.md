# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_warmset_preload

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `1966.486`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`pass` predicted_ms=`696.864` measured_ms=`656.781` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`pass` predicted_ms=`676.864` measured_ms=`655.2909999999999` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`pass` predicted_ms=`676.864` measured_ms=`654.414` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

