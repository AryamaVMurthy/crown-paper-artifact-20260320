# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `1`
- stream length: `4`

## scheduler_support_cache_aware

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `15271.2812`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_aware selected manifest voice-assistant-hybrid-small for step step-003-voice-after-vlm, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: docs/reports/mixed_default_sparse_search_objselect_20260318/runs/run_003/scheduler_support_cache_aware/logs/scheduler_support_cache_aware/step-003-voice-after-vlm/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`resident_set` status=`pass` predicted_ms=`6794.3615` measured_ms=`7662.7285560412165` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`resident_set` status=`pass` predicted_ms=`4855.4896` measured_ms=`7608.552623016294` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`error` predicted_ms=`676.864` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

