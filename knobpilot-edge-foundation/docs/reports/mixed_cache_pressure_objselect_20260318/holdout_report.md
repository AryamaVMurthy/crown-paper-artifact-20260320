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
- total latency ms: `{'min': 19192.7009, 'max': 19352.7388, 'mean': 19272.71985}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`
- failure reasons: `['Policy scheduler_support_cache_aware selected manifest voice-assistant-hybrid-small for step step-002-voice-after-vlm, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: docs/reports/mixed_cache_pressure_objselect_20260318/runs/run_001/scheduler_support_cache_aware/logs/scheduler_support_cache_aware/step-002-voice-after-vlm/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.']`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-after-vlm` workload=`voice_assistant` pass_count=`2` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-after-voice` workload=`multimodal_rag` pass_count=`2` / `2` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-005-voice-repeat` workload=`voice_assistant` pass_count=`2` / `2` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## scheduler_support_cache_oblivious

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 19046.6912, 'max': 24382.9978, 'mean': 21714.8445}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`
- failure reasons: `['Policy scheduler_support_cache_oblivious selected manifest voice-assistant-hybrid-small for step step-002-voice-after-vlm, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: docs/reports/mixed_cache_pressure_objselect_20260318/runs/run_002/scheduler_support_cache_oblivious/logs/scheduler_support_cache_oblivious/step-002-voice-after-vlm/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.']`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-after-vlm` workload=`voice_assistant` pass_count=`2` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-after-voice` workload=`multimodal_rag` pass_count=`2` / `2` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`2` / `2` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-005-voice-repeat` workload=`voice_assistant` pass_count=`2` / `2` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

## static_isolated_best

- pass count: `3` / `3`
- fail count: `0`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 19145.3354, 'max': 23770.0232, 'mean': 21365.361633333334}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`

### Steps

- `step-001-vlm-cold` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-after-vlm` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-rag-after-voice` workload=`multimodal_rag` pass_count=`3` / `3` selected=`['multimodal-rag-mixed-cpu']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-004-vlm-repeat` workload=`vlm_one_shot` pass_count=`3` / `3` selected=`['vlm-one-shot-cpu-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-005-voice-repeat` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

