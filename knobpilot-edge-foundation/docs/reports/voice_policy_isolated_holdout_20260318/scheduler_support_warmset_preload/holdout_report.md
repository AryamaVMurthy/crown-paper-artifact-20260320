# Live Scheduler Stream Holdout

- status: `fail`
- repeat count: `3`
- pass count: `2`
- fail count: `1`
- policy count: `1`

## scheduler_support_warmset_preload

- pass count: `2` / `3`
- fail count: `1`
- oracle flip count: `0` / `0`
- oracle flip rate: `None`
- total latency ms: `{'min': 1966.486, 'max': 1991.008, 'mean': 1978.747}`
- total regret ms: `{'min': 0.0, 'max': 0.0, 'mean': 0.0}`
- failure reasons: `['Policy scheduler_support_warmset_preload selected manifest voice-assistant-hybrid-small for step step-002-voice-repeat, and the device run failed with status error: Whisper instrumentation completed but did not emit both CPU and NPU transcript lines after explicit app-state reset. See log: /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_policy_isolated_holdout_20260318/scheduler_support_warmset_preload/runs/run_003/logs/scheduler_support_warmset_preload/step-002-voice-repeat/voice-assistant-hybrid-small/voice-assistant-hybrid-small_whisper_bundle.log. Remediation: inspect the captured logcat for partial execution, native crashes, or missing model seeds.']`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` pass_count=`3` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-002-voice-repeat` workload=`voice_assistant` pass_count=`2` / `3` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`
- `step-003-voice-repeat` workload=`voice_assistant` pass_count=`2` / `2` selected=`['voice-assistant-hybrid-small']` oracle_counts=`{}` oracle_flip_rate=`None`

