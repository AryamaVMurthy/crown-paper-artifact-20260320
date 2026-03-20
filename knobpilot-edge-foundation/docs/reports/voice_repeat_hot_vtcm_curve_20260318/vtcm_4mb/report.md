# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `3`

## static_vtcm_4mb

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `1966.78`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-vtcm-4mb` bundle=`serial` status=`pass` predicted_ms=`696.864` measured_ms=`659.856` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-vtcm-4mb` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`654.9110000000001` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-vtcm-4mb` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`652.013` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

