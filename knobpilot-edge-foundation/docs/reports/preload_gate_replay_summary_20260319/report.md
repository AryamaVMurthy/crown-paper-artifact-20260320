# Preload Gate Replay Summary

- trace count: `6`
- total baseline latency ms: `124651.416529`
- total counterfactual latency ms: `72615.319955`
- overall speedup: `1.716599`
- suppressed preload count: `8`

| source report | policy id | baseline ms | counterfactual ms | speedup | suppressed preloads |
| --- | --- | ---: | ---: | ---: | ---: |
| preload_gate_replay_voice_warmset_budgeted_20260319 | scheduler_support_warmset_budgeted | 12652.533 | 3900.579 | 3.243758 | 1 |
| preload_gate_replay_voice_warmset_budgeted_v3_20260319 | scheduler_support_warmset_budgeted | 12485.763 | 3860.64 | 3.234117 | 1 |
| preload_gate_replay_voice_warmset_budgeted_v4_20260319 | scheduler_support_warmset_budgeted | 3910.161 | 3910.161 | 1.0 | 1 |
| preload_gate_replay_voice_warmset_preload_pair_v2_20260319 | scheduler_support_warmset_preload | 12520.675 | 3884.496 | 3.223243 | 1 |
| preload_gate_replay_default_warmset_pair_v2_20260319 | scheduler_support_warmset_preload | 37798.039979 | 28566.585642 | 1.323156 | 2 |
| preload_gate_replay_default_warmset_pair_20260319_v2 | scheduler_support_warmset_preload | 45284.24455 | 28492.858313 | 1.589319 | 2 |
