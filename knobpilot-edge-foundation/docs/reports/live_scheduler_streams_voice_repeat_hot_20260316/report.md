# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `1995.845`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`658.796` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`677.702` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`659.347` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `1997.514`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`655.049` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`671.479` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`670.986` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `1973.496`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`654.007` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`661.153` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`658.336` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `2004.725`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`668.887` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`675.491` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`660.347` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`

