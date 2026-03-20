# Live Scheduler Stream Holdout

- status: `pass`
- repeat count: `3`
- pass count: `3`
- fail count: `0`
- policy count: `4`

## scheduler_support_cache_aware

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 17533.068, 'max': 26390.5742, 'mean': 21260.311866666667}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_cache_oblivious

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 17747.2429, 'max': 17850.8733, 'mean': 17799.058100000002}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`
- failure reasons: `['Policy scheduler_support_cache_oblivious selected manifest voice-assistant-hybrid-small for step step-003-voice-after-vlm, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: docs/reports/mixed_default_sparse_search_20260318/runs/run_003/scheduler_support_cache_oblivious/logs/scheduler_support_cache_oblivious/step-003-voice-after-vlm/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`2` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_oblivious

- pass count: `0` / `3`
- fail count: `3`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `None`
- total regret ms: `None`
- failure reasons: `['Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/mixed_default_sparse_search_20260318/runs/run_001/scheduler_support_oblivious/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/mixed_default_sparse_search_20260318/runs/run_002/scheduler_support_oblivious/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/mixed_default_sparse_search_20260318/runs/run_003/scheduler_support_oblivious/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`0` / `3` selected=`['multimodal-rag-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 17902.8446, 'max': 26732.7151, 'mean': 20907.739233333334}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

