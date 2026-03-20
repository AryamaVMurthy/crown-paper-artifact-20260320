# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `6434.427`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-cpu-small` bundle=`resident_set_with_preload` status=`pass` predicted_ms=`1154.4262` measured_ms=`2212.562159978319` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.cpu']` preloads=`['whisper.npu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-cpu-small` bundle=`resident_set` status=`pass` predicted_ms=`737.9962` measured_ms=`2094.8499929634854` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.cpu']` hot_after=`['gemma270.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-cpu-small` bundle=`resident_set` status=`pass` predicted_ms=`737.9962` measured_ms=`2127.014813010581` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.cpu']` hot_after=`['gemma270.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

