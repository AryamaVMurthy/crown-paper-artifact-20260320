# Live Scheduler Streams

- status: `pass`
- policy count: `3`
- failing policy count: `1`
- stream length: `3`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `17949.1838`
- total regret ms: `740.841`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`4855.4896` measured_ms=`6496.075142000336` preload_ms=`0.0` regret_ms=`740.8410389907658` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`['fastvlm.npu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial_with_preload` status=`pass` predicted_ms=`5811.1702` measured_ms=`5752.419127995381` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`['fastvlm.cpu']` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` bundle=`serial` status=`pass` predicted_ms=`5811.1702` measured_ms=`5700.689516990678` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_cache_oblivious

- status: `fail`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_oblivious selected manifest vlm-one-shot-cpu-small for step step-001-vlm-cold, and the device run failed with status error: Command failed with rc=139: adb shell 'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt='"'"'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]'"'"' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 '
See log: docs/reports/live_scheduler_streams_vlm_reset_cold_h1_focus_20260318/runs/run_003/logs/scheduler_support_cache_oblivious/step-001-vlm-cold/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`error` predicted_ms=`4855.4896` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `19344.2526`
- total regret ms: `2130.4803`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`6449.327367998194` preload_ms=`0.0` regret_ms=`734.324398013996` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`6055.4896` measured_ms=`6451.3300379912835` preload_ms=`0.0` regret_ms=`690.923207992455` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-reset` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`6055.4896` measured_ms=`6443.595225980971` preload_ms=`0.0` regret_ms=`705.232686974341` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

