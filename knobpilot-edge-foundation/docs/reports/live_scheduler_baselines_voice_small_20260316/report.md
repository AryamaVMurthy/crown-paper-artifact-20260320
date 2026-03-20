# Live Scheduler vs Static Baselines

- status: `pass`
- workload count: `1`
- runtime state: `{'queue_depth': 1, 'thermal_headroom': 0.8, 'hot_stage_ids': []}`

## voice_assistant

- scheduler selected manifest: `voice-assistant-hybrid-small`
- measured best manifest: `voice-assistant-hybrid-small`
- scheduler regret ms: `0.0`
- scheduler prediction error ms: `51.956999999999994`

### Candidates

- `voice-assistant-cpu-small` policy=`static_cpu` predicted_ms=`1154.4262` measured_ms=`1474.343402989325` selected=`False` best=`False`
- `voice-assistant-hybrid-small` policy=`support_aware` predicted_ms=`696.864` measured_ms=`644.907` selected=`True` best=`True`
- `voice-assistant-npu-small` policy=`latency_first` predicted_ms=`4763.864` measured_ms=`4765.487` selected=`False` best=`False`

### Static Baselines

- `static_cpu`: manifest=`voice-assistant-cpu-small` latency_ms=`1474.343402989325` speedup_vs_scheduler=`2.28613335409497`

