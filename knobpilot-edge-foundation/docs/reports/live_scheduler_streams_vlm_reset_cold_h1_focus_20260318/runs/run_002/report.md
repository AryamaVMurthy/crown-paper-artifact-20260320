# Live Scheduler Streams

- status: `pass`
- policy count: `3`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `22375.9913`
- total regret ms: `56.3017`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`4855.4896` measured_ms=`7443.494484003168` preload_ms=`0.0` regret_ms=`5.1298909820616245` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`['fastvlm.npu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`5811.1702` measured_ms=`7583.465689996956` preload_ms=`0.0` regret_ms=`51.17178097134456` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`['fastvlm.cpu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`7349.031115998514` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `21808.355`
- total regret ms: `297.3142`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`8151.231652009301` preload_ms=`0.0` regret_ms=`297.3142479895614` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`7508.435273979558` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`6148.68806998129` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `19974.7859`
- total regret ms: `2590.4115`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`6696.042073017452` preload_ms=`0.0` regret_ms=`830.1780040201265` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`6055.4896` measured_ms=`6595.159808988683` preload_ms=`0.0` regret_ms=`825.5514639895409` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`6055.4896` measured_ms=`6683.584065991454` preload_ms=`0.0` regret_ms=`934.6820540085901` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

