# Live Scheduler Stream Holdout

- status: `pass`
- repeat count: `3`
- pass count: `3`
- fail count: `0`
- policy count: `3`

## scheduler_support_cache_aware

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 17052.9499, 'max': 17755.7497, 'mean': 17501.249133333335}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_cache_oblivious

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 17106.9495, 'max': 17747.6074, 'mean': 17441.565166666667}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_isolated_best

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 17297.2962, 'max': 17702.484, 'mean': 17499.8901}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`
- failure reasons: `['Policy static_isolated_best selected manifest vlm-one-shot-cpu-small for step step-004-vlm-repeat, and the device run failed with status error: Command failed with rc=139: adb shell \'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt=\'"\'"\'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]\'"\'"\' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 \'\nSee log: docs/reports/mixed_default_bounded_search_20260318/runs/run_002/static_isolated_best/logs/static_isolated_best/step-004-vlm-repeat/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log']`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`2` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`

