# Live Scheduler Stream Holdout

- status: `pass`
- repeat count: `3`
- pass count: `3`
- fail count: `0`
- policy count: `3`

## scheduler_support_cache_aware

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 3871.835, 'max': 3924.0, 'mean': 3894.493}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_warmset_budgeted

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 3856.433, 'max': 3883.991, 'mean': 3873.2146666666667}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_warmset_preload

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 12726.56, 'max': 12768.158, 'mean': 12746.459}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

