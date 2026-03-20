# Live Scheduler Stream Holdout

- status: `fail`
- repeat count: `3`
- pass count: `0`
- fail count: `3`
- policy count: `6`

## scheduler_support_cache_aware

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 19216.1926, 'max': 19323.7359, 'mean': 19279.853099999997}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_cache_oblivious

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 19152.4449, 'max': 19243.9558, 'mean': 19184.448099999998}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_oblivious

- pass count: `0` / `3`
- fail count: `3`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `None`
- total regret ms: `None`
- failure reasons: `['Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/live_scheduler_streams_rag_repeat_hot_20260318_rerun/runs/run_001/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/live_scheduler_streams_rag_repeat_hot_20260318_rerun/runs/run_002/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/live_scheduler_streams_rag_repeat_hot_20260318_rerun/runs/run_003/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`0` / `3` selected=`['multimodal-rag-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_warmset_budgeted

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 19175.7371, 'max': 19331.6717, 'mean': 19259.332466666663}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_warmset_preload

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 19167.8275, 'max': 19334.236, 'mean': 19242.5711}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 19122.2138, 'max': 19211.1341, 'mean': 19173.4343}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-repeat` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

