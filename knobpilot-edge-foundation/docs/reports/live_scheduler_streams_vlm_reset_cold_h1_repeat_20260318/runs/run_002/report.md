# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `23529.6772`
- total regret ms: `1283.3197`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`4855.4896` measured_ms=`7172.633217007387` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`['fastvlm.npu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`5811.1702` measured_ms=`7976.297345012426` preload_ms=`0.0` regret_ms=`540.3429800353479` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`['fastvlm.cpu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`8380.746659997385` preload_ms=`0.0` regret_ms=`742.9767360154074` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

