# Live Scheduler Stream Holdout

- status: `pass`
- repeat count: `3`
- pass count: `3`
- fail count: `0`
- policy count: `3`

## scheduler_support_cache_aware

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 17931.9238, 'max': 18483.8769, 'mean': 18207.90035}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`
- failure reasons: `['Policy scheduler_support_cache_aware selected manifest voice-assistant-hybrid-small for step step-005-voice-repeat, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: docs/reports/mixed_cache_pressure_bounded_search_20260318/runs/run_003/scheduler_support_cache_aware/logs/scheduler_support_cache_aware/step-005-voice-repeat/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.']`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-after-voice` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-005-voice-repeat` workload=`voice_assistant` pass_count=`2` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_cache_oblivious

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18347.8953, 'max': 18819.2065, 'mean': 18546.832899999998}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-after-voice` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-005-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 18455.0497, 'max': 18583.9546, 'mean': 18523.9102}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-after-voice` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-005-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

