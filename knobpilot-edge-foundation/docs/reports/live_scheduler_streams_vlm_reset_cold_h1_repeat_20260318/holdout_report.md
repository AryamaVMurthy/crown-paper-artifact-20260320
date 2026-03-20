# Live Scheduler Stream Holdout

- status: `fail`
- repeat count: `3`
- pass count: `2`
- fail count: `1`
- policy count: `1`

## scheduler_support_cache_aware

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `5` / `7`
- oracle flip rate: `0.7142857142857143`
- total latency ms: `{'min': 23529.6772, 'max': 24380.7212, 'mean': 23955.1992}`
- total regret ms: `{'min': 710.0938, 'max': 1283.3197, 'mean': 996.70675}`
- failure reasons: `['Policy scheduler_support_cache_aware selected manifest vlm-one-shot-cpu-small for step step-001-vlm-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt=\'"\'"\'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]\'"\'"\' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 \'\nSee log: docs/reports/live_scheduler_streams_vlm_reset_cold_h1_repeat_20260318/runs/run_001/logs/scheduler_support_cache_aware/step-001-vlm-cold/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log']`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`2` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-cpu-small': 2, 'vlm-one-shot-npu-small': 1}` oracle_flip_rate=`0.3333333333333333`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-npu-small']` oracle_counts=`{'vlm-one-shot-cpu-small': 2}` oracle_flip_rate=`1.0`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-npu-small']` oracle_counts=`{'vlm-one-shot-cpu-small': 2}` oracle_flip_rate=`1.0`

