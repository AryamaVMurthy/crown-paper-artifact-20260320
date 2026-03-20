# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `1`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `15958.1387`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5212.830791002489` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5373.62843300798` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5371.679497999139` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_cache_oblivious

- status: `fail`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `10885.8519`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_oblivious selected manifest vlm-one-shot-cpu-small for step step-003-vlm-reset, and the device run failed with status error: Command failed with rc=139: adb shell 'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt='"'"'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]'"'"' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 '
See log: docs/reports/live_scheduler_streams_vlm_reset_cold_20260316/logs/scheduler_support_cache_oblivious/step-003-vlm-reset/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5446.32445499883` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5439.527488997555` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`error` predicted_ms=`4855.4896` measured_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `16491.0047`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5525.008889992023` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5466.845158996875` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5499.150627991185` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `16579.9793`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5495.411377007258` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5538.53675899154` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5546.031187986955` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`

