# Preload Gate Replay

- policy id: `scheduler_support_warmset_preload`
- baseline total latency ms: `37798.039979`
- counterfactual total latency ms: `28566.585642`
- speedup vs baseline: `1.323156`
- suppressed preload count: `2`

| step_id | recorded_preloads | replayed_preloads | recorded_total_ms | replayed_total_ms |
| --- | --- | --- | --- | --- |
| step-001-rag-cold | ['fastvlm.cpu'] | [] | 19343.193643006194 | 11404.651305994881 |
| step-002-vlm-after-rag | ['whisper.cpu'] | [] | 9208.110678005254 | 7915.198678005254 |
| step-003-voice-after-vlm | [] | [] | 1300.854 | 1300.854 |
| step-004-vlm-repeat | [] | [] | 7945.8816580008715 | 7945.8816580008715 |
