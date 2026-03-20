# Live Scheduler Streams

- status: `pass`
- policy count: `3`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `17363.3257`
- total regret ms: `527.9242`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`4855.4896` measured_ms=`6106.748344987864` preload_ms=`0.0` regret_ms=`527.9242009855807` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`['fastvlm.npu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`5811.1702` measured_ms=`5646.107173990458` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`['fastvlm.cpu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`5610.470227984479` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `17396.7077`
- total regret ms: `562.9037`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`6181.002294993959` preload_ms=`0.0` regret_ms=`562.9037090111524` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`5626.030473998981` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`5589.6749240055215` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `19292.6994`
- total regret ms: `1137.6026`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`6178.465542994672` preload_ms=`0.0` regret_ms=`571.6512249782681` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`6055.4896` measured_ms=`6196.614516986301` preload_ms=`0.0` regret_ms=`565.9514110011514` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`6055.4896` measured_ms=`6917.619357991498` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

