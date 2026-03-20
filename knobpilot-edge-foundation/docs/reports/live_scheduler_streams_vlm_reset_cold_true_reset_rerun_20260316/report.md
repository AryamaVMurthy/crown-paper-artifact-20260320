# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `17061.422`
- total regret ms: `382.9521`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5517.695369999274` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5698.523219994968` regret_ms=`86.40405799087603` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5845.2033789944835` regret_ms=`296.54805299651343` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `17637.0991`
- total regret ms: `841.085`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5815.105721005239` regret_ms=`257.50306800182443` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5893.5874519957` regret_ms=`263.5715320066083` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5928.405964004924` regret_ms=`320.0103540002601` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `18013.3678`
- total regret ms: `1104.2593`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6013.547572991229` regret_ms=`415.10454200033564` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5966.382645012345` regret_ms=`340.221531005227` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6033.437600010075` regret_ms=`348.9332620083587` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `18149.4277`
- total regret ms: `1186.1102`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6004.236103006406` regret_ms=`330.73448001232464` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6029.206844003056` regret_ms=`389.14772000862285` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6115.984717995161` regret_ms=`466.22804799699225` hot_before=`[]` hot_after=`['fastvlm.cpu']`

