# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `15513.5024`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`5077.238411002327` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`5012.6423` measured_ms=`5198.721305001527` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`5012.6423` measured_ms=`5237.5427090446465` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

