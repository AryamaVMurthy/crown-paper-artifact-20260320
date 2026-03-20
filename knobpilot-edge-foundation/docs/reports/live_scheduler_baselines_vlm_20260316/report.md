# Live Scheduler vs Static Baselines

- status: `pass`
- workload count: `1`
- runtime state: `{'queue_depth': 1, 'thermal_headroom': 0.8, 'hot_stage_ids': []}`

## vlm_one_shot

- scheduler selected manifest: `vlm-one-shot-cpu-small`
- measured best manifest: `vlm-one-shot-cpu-small`
- scheduler regret ms: `0.0`
- scheduler prediction error ms: `35.77735800611117`

### Candidates

- `vlm-one-shot-cpu-small` policy=`static_cpu` predicted_ms=`4883.267` measured_ms=`4847.489641993889` selected=`True` best=`True`
- `vlm-one-shot-npu-small` policy=`support_aware` predicted_ms=`5869.1915` measured_ms=`5803.170202998444` selected=`False` best=`False`

### Static Baselines

- `static_cpu`: manifest=`vlm-one-shot-cpu-small` latency_ms=`4847.489641993889` speedup_vs_scheduler=`1.0`

