# Live Scheduler Stream Holdout

- status: `fail`
- repeat count: `3`
- pass count: `0`
- fail count: `3`
- policy count: `1`

## scheduler_support_cache_aware

- pass count: `0` / `3`
- fail count: `3`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `None`
- total regret ms: `None`
- failure reasons: `['Policy scheduler_support_cache_aware selected manifest voice-assistant-hybrid-small for step step-001-voice-cold, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_scheduler_compare_voice_repeat_hot_guarded_holdout_20260318/legacy/runs/run_001/logs/scheduler_support_cache_aware/step-001-voice-cold/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.', 'Policy scheduler_support_cache_aware selected manifest voice-assistant-hybrid-small for step step-001-voice-cold, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_scheduler_compare_voice_repeat_hot_guarded_holdout_20260318/legacy/runs/run_002/logs/scheduler_support_cache_aware/step-001-voice-cold/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.', 'Policy scheduler_support_cache_aware selected manifest voice-assistant-hybrid-small for step step-001-voice-cold, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_scheduler_compare_voice_repeat_hot_guarded_holdout_20260318/legacy/runs/run_003/logs/scheduler_support_cache_aware/step-001-voice-cold/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.']`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` pass_count=`0` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

