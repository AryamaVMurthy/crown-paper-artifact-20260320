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
- total latency ms: `{'min': 18742.2199, 'max': 18802.7046, 'mean': 18768.300033333333}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_cache_oblivious

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18703.8936, 'max': 18777.9006, 'mean': 18731.1409}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_oblivious

- pass count: `0` / `3`
- fail count: `3`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `None`
- total regret ms: `None`
- failure reasons: `['Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/live_scheduler_streams_rag_reset_cold_20260318/runs/run_001/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/live_scheduler_streams_rag_reset_cold_20260318/runs/run_002/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/live_scheduler_streams_rag_reset_cold_20260318/runs/run_003/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`0` / `3` selected=`['multimodal-rag-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_warmset_budgeted

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18749.9363, 'max': 18929.0572, 'mean': 18846.434666666668}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_warmset_preload

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18760.2, 'max': 18854.7307, 'mean': 18813.3296}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18818.0499, 'max': 18910.7992, 'mean': 18852.831733333336}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-reset` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

