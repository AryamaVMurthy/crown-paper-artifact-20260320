# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `0`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `16883.1839`
- total regret ms: `74.2378`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5516.999575993395` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5659.185846991022` regret_ms=`3.3124609908554703` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5706.998503999785` regret_ms=`70.92528999783099` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `17539.8867`
- total regret ms: `690.5492`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5767.3708320071455` regret_ms=`137.94190500630066` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5877.894340999774` regret_ms=`259.0153310011374` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5894.621503990493` regret_ms=`293.5919679875951` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `17845.3479`
- total regret ms: `1011.8739`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5909.6783450077055` regret_ms=`333.9995900023496` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5957.39844700438` regret_ms=`346.2587079993682` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5978.271066007437` regret_ms=`331.61564101465046` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `18079.6761`
- total regret ms: `1212.2889`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6042.416212003445` regret_ms=`391.93387000705115` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6019.547292002244` regret_ms=`377.29233999561984` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`6017.712600994855` regret_ms=`443.0626450048294` hot_before=`[]` hot_after=`['fastvlm.cpu']`

