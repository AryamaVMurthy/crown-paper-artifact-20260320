# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `1`
- stream length: `3`

## scheduler_support_cache_aware

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_aware selected manifest voice-assistant-hybrid-small for step step-001-voice-cold, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_scheduler_compare_voice_repeat_hot_guarded_holdout_20260318/legacy/runs/run_002/logs/scheduler_support_cache_aware/step-001-voice-cold/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial_with_preload` status=`error` predicted_ms=`696.864` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`['whisper.npu']` executed_preloads=`[]` skipped_preloads=`[]`

