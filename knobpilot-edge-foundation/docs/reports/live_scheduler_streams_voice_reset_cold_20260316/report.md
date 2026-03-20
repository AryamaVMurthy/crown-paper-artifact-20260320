# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `2031.384`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`664.7909999999999` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`689.295` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-003-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`677.298` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `2003.683`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`666.309` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`666.302` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-003-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`671.072` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `2013.69`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`674.277` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`663.618` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-003-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`675.795` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `2015.117`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`663.126` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-002-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`677.624` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`
- `step-003-voice-reset` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`674.367` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']`

