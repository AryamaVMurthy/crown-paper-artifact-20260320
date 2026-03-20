# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `1979.384`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`667.251` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`651.616` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`660.517` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `1999.096`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`667.476` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`670.955` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`660.665` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `2000.394`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`658.856` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`671.672` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`669.866` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `2001.109`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`668.862` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`661.374` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`670.873` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']`

