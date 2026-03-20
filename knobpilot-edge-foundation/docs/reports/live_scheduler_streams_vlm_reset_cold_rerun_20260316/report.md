# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `1`
- stream length: `3`

## scheduler_support_cache_aware

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_aware selected manifest vlm-one-shot-cpu-small for step step-001-vlm-cold, and the device run failed with status error: Command failed with rc=139: adb shell 'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt='"'"'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]'"'"' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 '
See log: docs/reports/live_scheduler_streams_vlm_reset_cold_rerun_20260316/logs/scheduler_support_cache_aware/step-001-vlm-cold/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`error` predicted_ms=`4855.4896` measured_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `16195.9276`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5361.0672209906625` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5377.664883999387` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5457.1954809944145` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## scheduler_support_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `16544.0874`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5481.2377670023125` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5534.830766991945` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5528.018900993629` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `16651.6532`
- total regret ms: `0.0`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5546.200188997318` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5561.995600000955` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5543.457383988425` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.cpu']`

