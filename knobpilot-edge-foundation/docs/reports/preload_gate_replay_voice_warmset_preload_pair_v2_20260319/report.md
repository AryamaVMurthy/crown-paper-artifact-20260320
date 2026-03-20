# Preload Gate Replay

- policy id: `scheduler_support_warmset_preload`
- baseline total latency ms: `12520.675`
- counterfactual total latency ms: `3884.496`
- speedup vs baseline: `3.223243`
- suppressed preload count: `1`

| step_id | recorded_preloads | replayed_preloads | recorded_total_ms | replayed_total_ms |
| --- | --- | --- | --- | --- |
| step-001-voice-cold | ['whisper.npu'] | [] | 9932.023000000001 | 1295.844 |
| step-002-voice-repeat | [] | [] | 1292.105 | 1292.105 |
| step-003-voice-repeat | [] | [] | 1296.547 | 1296.547 |
