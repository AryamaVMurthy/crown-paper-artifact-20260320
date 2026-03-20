# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `1`
- stream length: `3`

## scheduler_support_cache_aware

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_aware selected manifest vlm-one-shot-cpu-small for step step-001-vlm-cold, and the device run failed with status error: Command failed with rc=139: adb shell 'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt='"'"'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]'"'"' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1  --cache_dir=/data/local/tmp/knobpilot_cache/fastvlm_cpu'
See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_scheduler_compare_vlm_repeat_hot_20260318/resident_set/logs/scheduler_support_cache_aware/step-001-vlm-cold/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`resident_set` status=`error` predicted_ms=`4855.4896` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

