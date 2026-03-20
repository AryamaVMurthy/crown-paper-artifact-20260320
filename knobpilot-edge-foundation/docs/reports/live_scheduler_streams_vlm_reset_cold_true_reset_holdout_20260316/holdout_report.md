# Live Scheduler Stream Holdout

- status: `fail`
- repeat count: `3`
- pass count: `2`
- fail count: `1`
- policy count: `4`

## scheduler_support_cache_aware

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `8` / `9`
- oracle flip rate: `0.8888888888888888`
- total latency ms: `{'min': 16883.1839, 'max': 18428.7372, 'mean': 17801.09473333333}`
- total regret ms: `{'min': 74.2378, 'max': 1373.2806, 'mean': 906.6542}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-cpu-small': 1, 'vlm-one-shot-npu-small': 2}` oracle_flip_rate=`0.6666666666666666`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`

## scheduler_support_cache_oblivious

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `8` / `8`
- oracle flip rate: `1.0`
- total latency ms: `{'min': 17539.8867, 'max': 18655.5066, 'mean': 18097.696649999998}`
- total regret ms: `{'min': 690.5492, 'max': 1435.2867, 'mean': 1062.91795}`
- failure reasons: `['Policy scheduler_support_cache_oblivious selected manifest vlm-one-shot-cpu-small for step step-002-vlm-reset, and the device run failed with status error: Command failed with rc=139: adb shell \'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt=\'"\'"\'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]\'"\'"\' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 \'\nSee log: docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_holdout_20260316/runs/run_002/logs/scheduler_support_cache_oblivious/step-002-vlm-reset/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log']`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`2` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 2}` oracle_flip_rate=`1.0`

## scheduler_support_oblivious

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `9` / `9`
- oracle flip rate: `1.0`
- total latency ms: `{'min': 17845.3479, 'max': 18800.3145, 'mean': 18342.711666666666}`
- total regret ms: `{'min': 1011.8739, 'max': 1604.7908, 'mean': 1304.6478}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `9` / `9`
- oracle flip rate: `1.0`
- total latency ms: `{'min': 18079.6761, 'max': 18872.4677, 'mean': 18491.306466666665}`
- total regret ms: `{'min': 1212.2889, 'max': 1517.274, 'mean': 1390.4977333333334}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-002-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`
- `step-003-vlm-reset` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{'vlm-one-shot-npu-small': 3}` oracle_flip_rate=`1.0`

