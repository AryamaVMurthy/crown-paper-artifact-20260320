# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `18428.7372`
- total regret ms: `1373.2806`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6063.491954002529` regret_ms=`400.19853800185956` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6131.6339040058665` regret_ms=`472.76187599345576` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6233.611378993373` regret_ms=`500.3202039952157` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `18655.5066`
- total regret ms: `1435.2867`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6216.097108001122` regret_ms=`478.1524330028333` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6220.921473010094` regret_ms=`467.5597380119143` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6218.488063008408` regret_ms=`489.5745780086145` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `18800.3145`
- total regret ms: `1604.7908`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6257.312233996345` regret_ms=`525.3128719923552` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6261.76743900578` regret_ms=`516.9543600059114` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6281.2347970029805` regret_ms=`562.5235210027313` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `18872.4677`
- total regret ms: `1517.274`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6238.584505001199` regret_ms=`445.7409619935788` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6300.585710996529` regret_ms=`554.0932139847428` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6333.297450008104` regret_ms=`517.4397970113205` hot_before=`[]` hot_after=`['fastvlm.cpu']`

