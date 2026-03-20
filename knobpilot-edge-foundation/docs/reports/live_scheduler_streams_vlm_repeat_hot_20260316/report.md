# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `15222.4368`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`4927.785291001783` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5114.830524005811` regret_ms=`0.0` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5179.8210039996775` regret_ms=`0.0` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `15937.3808`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5256.470933993114` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5301.044897991233` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5379.864921997068` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `16107.4683`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5365.226991998497` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5336.358479005867` regret_ms=`0.0` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5405.882846011082` regret_ms=`0.0` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `16155.1547`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5391.970608994598` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5380.078920992673` regret_ms=`0.0` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5383.105150991469` regret_ms=`0.0` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']`

