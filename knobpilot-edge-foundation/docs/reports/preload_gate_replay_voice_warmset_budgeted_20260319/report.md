# Preload Gate Replay

- policy id: `scheduler_support_warmset_budgeted`
- baseline total latency ms: `12652.533`
- counterfactual total latency ms: `3900.579`
- speedup vs baseline: `3.243758`
- suppressed preload count: `1`

| step_id | recorded_preloads | replayed_preloads | recorded_total_ms | replayed_total_ms |
| --- | --- | --- | --- | --- |
| step-001-voice-cold | ['voice-assistant-npu-small'] | [] | 10050.655999999999 | 1298.702 |
| step-002-voice-repeat | [] | [] | 1308.096 | 1308.096 |
| step-003-voice-repeat | [] | [] | 1293.781 | 1293.781 |
