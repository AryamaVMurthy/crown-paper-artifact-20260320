# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `1`
- stream length: `3`

## scheduler_support_warmset_preload

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `652.023`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_warmset_preload selected manifest voice-assistant-hybrid-small for step step-002-voice-repeat, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_policy_isolated_holdout_20260318/scheduler_support_warmset_preload/runs/run_003/logs/scheduler_support_warmset_preload/step-002-voice-repeat/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`pass` predicted_ms=`696.864` measured_ms=`652.023` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`resident_set` status=`error` predicted_ms=`676.864` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

