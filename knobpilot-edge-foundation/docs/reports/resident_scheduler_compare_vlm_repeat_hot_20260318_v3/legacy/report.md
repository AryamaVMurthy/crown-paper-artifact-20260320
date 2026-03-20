# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `1`
- stream length: `3`

## scheduler_support_cache_aware

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `10614.4159`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_aware selected manifest vlm-one-shot-cpu-small for step step-003-vlm-repeat, and the device run failed with status error: Command failed with rc=139: adb shell 'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt='"'"'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]'"'"' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 '
See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_scheduler_compare_vlm_repeat_hot_20260318_v3/legacy/logs/scheduler_support_cache_aware/step-003-vlm-repeat/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`4855.4896` measured_ms=`5277.435899944976` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`pass` predicted_ms=`5012.6423` measured_ms=`5336.980007006787` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`error` predicted_ms=`5012.6423` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.cpu']` hot_after=`['fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

