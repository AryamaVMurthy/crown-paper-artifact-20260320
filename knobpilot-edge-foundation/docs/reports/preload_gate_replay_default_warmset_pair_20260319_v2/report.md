# Preload Gate Replay

- policy id: `scheduler_support_warmset_preload`
- baseline total latency ms: `45284.24455`
- counterfactual total latency ms: `28492.858313`
- speedup vs baseline: `1.589319`
- suppressed preload count: `2`

| step_id | recorded_preloads | replayed_preloads | recorded_total_ms | replayed_total_ms |
| --- | --- | --- | --- | --- |
| step-001-rag-cold | ['fastvlm.cpu'] | [] | 19368.639710007934 | 11427.169472995682 |
| step-002-vlm-after-rag | ['whisper.npu'] | [] | 16810.72818300969 | 7960.812183009693 |
| step-003-voice-after-vlm | [] | [] | 1291.078 | 1291.078 |
| step-004-vlm-repeat | [] | [] | 7813.798657007283 | 7813.798657007283 |
