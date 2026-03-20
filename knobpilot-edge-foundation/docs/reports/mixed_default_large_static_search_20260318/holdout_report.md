# Live Scheduler Stream Holdout

- status: `pass`
- repeat count: `3`
- pass count: `3`
- fail count: `0`
- policy count: `5`

## scheduler_support_cache_aware

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18883.9534, 'max': 22912.6039, 'mean': 20251.7205}`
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
- total latency ms: `{'min': 18732.3911, 'max': 23206.7699, 'mean': 20969.5805}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`
- failure reasons: `['Policy scheduler_support_cache_oblivious selected manifest voice-assistant-hybrid-small for step step-003-voice-after-vlm, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: docs/reports/mixed_default_large_static_search_20260318/runs/run_001/scheduler_support_cache_oblivious/logs/scheduler_support_cache_oblivious/step-003-voice-after-vlm/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`2` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18868.9536, 'max': 25972.0533, 'mean': 21373.718266666667}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_large_npu_mix

- pass count: `0` / `3`
- fail count: `3`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `None`
- total regret ms: `None`
- failure reasons: `['Policy static_large_npu_mix selected manifest multimodal-rag-large for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export ADSP_LIBRARY_PATH=\'"\'"\'/data/local/tmp/litert_matrix_20260314/runtime_clean/hexagon-v79;/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp\'"\'"\' && export LITERT_LM_EVENT_MODE=1 && export LITERT_LM_NPU_AUX_BACKEND=cpu && export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main --backend=npu --model_path=/data/local/tmp/graphpilot_edge/Gemma3-1B-IT_q4_ekv1280_sm8750.litertlm --litert_dispatch_lib_dir=/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a man? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=yes\'\nSee log: docs/reports/mixed_default_large_static_search_20260318/runs/run_001/static_large_npu_mix/logs/static_large_npu_mix/step-001-rag-cold/multimodal-rag-large/multimodal-rag-large_gemma_positive.log', 'Policy static_large_npu_mix selected manifest multimodal-rag-large for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export ADSP_LIBRARY_PATH=\'"\'"\'/data/local/tmp/litert_matrix_20260314/runtime_clean/hexagon-v79;/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp\'"\'"\' && export LITERT_LM_EVENT_MODE=1 && export LITERT_LM_NPU_AUX_BACKEND=cpu && export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main --backend=npu --model_path=/data/local/tmp/graphpilot_edge/Gemma3-1B-IT_q4_ekv1280_sm8750.litertlm --litert_dispatch_lib_dir=/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a man? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=yes\'\nSee log: docs/reports/mixed_default_large_static_search_20260318/runs/run_002/static_large_npu_mix/logs/static_large_npu_mix/step-001-rag-cold/multimodal-rag-large/multimodal-rag-large_gemma_positive.log', 'Policy static_large_npu_mix selected manifest multimodal-rag-large for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export ADSP_LIBRARY_PATH=\'"\'"\'/data/local/tmp/litert_matrix_20260314/runtime_clean/hexagon-v79;/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp\'"\'"\' && export LITERT_LM_EVENT_MODE=1 && export LITERT_LM_NPU_AUX_BACKEND=cpu && export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main --backend=npu --model_path=/data/local/tmp/graphpilot_edge/Gemma3-1B-IT_q4_ekv1280_sm8750.litertlm --litert_dispatch_lib_dir=/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a man? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=yes\'\nSee log: docs/reports/mixed_default_large_static_search_20260318/runs/run_003/static_large_npu_mix/logs/static_large_npu_mix/step-001-rag-cold/multimodal-rag-large/multimodal-rag-large_gemma_positive.log']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`0` / `3` selected=`['multimodal-rag-large']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_large_cpu_mix

- pass count: `0` / `3`
- fail count: `3`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `None`
- total regret ms: `None`
- failure reasons: `['Policy static_large_cpu_mix selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/mixed_default_large_static_search_20260318/runs/run_001/static_large_cpu_mix/logs/static_large_cpu_mix/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy static_large_cpu_mix selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/mixed_default_large_static_search_20260318/runs/run_002/static_large_cpu_mix/logs/static_large_cpu_mix/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log', 'Policy static_large_cpu_mix selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell \'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt=\'"\'"\'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit\nDoes the caption describe a dog? Reply exactly with yes or no.\'"\'"\' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no\'\nSee log: docs/reports/mixed_default_large_static_search_20260318/runs/run_003/static_large_cpu_mix/logs/static_large_cpu_mix/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`0` / `3` selected=`['multimodal-rag-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`

