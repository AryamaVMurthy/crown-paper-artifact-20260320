# Live Scheduler Stream Holdout

- status: `fail`
- repeat count: `3`
- pass count: `2`
- fail count: `1`
- policy count: `3`

## scheduler_support_cache_aware

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `4` / `9`
- oracle flip rate: `0.4444444444444444`
- total latency ms: `{'min': 17363.3257, 'max': 22375.9913, 'mean': 19229.500266666666}`
- total regret ms: `{'min': 56.3017, 'max': 740.841, 'mean': 441.68896666666666}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-npu-small']` oracle_counts=`{'vlm-one-shot-cpu-small': 1, 'vlm-one-shot-npu-small': 2}` oracle_flip_rate=`0.3333333333333333`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-npu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`0.0`

## scheduler_support_cache_oblivious

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `3` / `7`
- oracle flip rate: `0.42857142857142855`
- total latency ms: `{'min': 17396.7077, 'max': 21808.355, 'mean': 19602.531349999997}`
- total regret ms: `{'min': 297.3142, 'max': 562.9037, 'mean': 430.10895}`
- failure reasons: `['Policy scheduler_support_cache_oblivious selected manifest vlm-one-shot-cpu-small for step step-001-vlm-cold, and the device run failed with status error: Command failed with rc=139: adb shell \'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt=\'"\'"\'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]\'"\'"\' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 \'\nSee log: docs/reports/live_scheduler_streams_vlm_reset_cold_h1_focus_20260318/runs/run_003/logs/scheduler_support_cache_oblivious/step-001-vlm-cold/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log']`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`2` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-npu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 2}` oracle_flip_rate=`0.0`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-npu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 2}` oracle_flip_rate=`0.0`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `8` / `9`
- oracle flip rate: `0.8888888888888888`
- total latency ms: `{'min': 19292.6994, 'max': 19974.7859, 'mean': 19537.245966666665}`
- total regret ms: `{'min': 1137.6026, 'max': 2590.4115, 'mean': 1952.8314666666668}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-cpu-small': 1, 'vlm-one-shot-npu-small': 2}` oracle_flip_rate=`0.6666666666666666`

