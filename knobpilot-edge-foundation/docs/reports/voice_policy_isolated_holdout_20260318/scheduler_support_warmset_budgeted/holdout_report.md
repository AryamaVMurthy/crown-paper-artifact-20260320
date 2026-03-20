# Live Scheduler Stream Holdout

- status: `pass`
- repeat count: `3`
- pass count: `3`
- fail count: `0`
- policy count: `1`

## scheduler_support_warmset_budgeted

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 1963.113, 'max': 1978.976, 'mean': 1969.1696666666667}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

