# Live Scheduler vs Static Baselines

- status: `pass`
- workload count: `1`
- runtime state: `{'queue_depth': 1, 'thermal_headroom': 0.8, 'hot_stage_ids': []}`

## multimodal_rag

- scheduler selected manifest: `multimodal-rag-mixed-cpu`
- measured best manifest: `multimodal-rag-mixed-cpu`
- scheduler regret ms: `0.0`
- scheduler prediction error ms: `288.2372289956811`

### Candidates

- `multimodal-rag-mixed-gpu` policy=`support_aware` predicted_ms=`8480.618` measured_ms=`8248.27671700191` selected=`False` best=`False`
- `multimodal-rag-mixed-cpu` policy=`fallback_retrieval_cpu` predicted_ms=`6794.3615` measured_ms=`6506.124271004319` selected=`True` best=`True`

