# 2026-03-19 Preload-Gate Replay Summary

## Method

Recorded scheduler traces were replayed through the resident-window preload gate with the new lease-aware queue and net-benefit metadata enabled. The replay preserves the recorded manifest selection and suppresses only serialized preloads when the gate rejects them.

## Results

| Source report | Policy | Baseline total (ms) | Counterfactual total (ms) | Speedup |
| --- | --- | ---: | ---: | ---: |
| `live_scheduler_streams_voice_repeat_hot_warmset_budgeted_20260317/report.json` | `scheduler_support_warmset_budgeted` | `12652.533` | `3900.579` | `3.243758x` |
| `live_scheduler_streams_voice_repeat_hot_warmset_budgeted_v3_20260317/report.json` | `scheduler_support_warmset_budgeted` | `12485.763` | `3860.640` | `3.234117x` |
| `live_scheduler_streams_voice_repeat_hot_warmset_pair_v2_20260317/report.json` | `scheduler_support_warmset_preload` | `12520.675` | `3884.496` | `3.223243x` |

## Interpretation

The counterfactual replay is stable across three recorded voice warm-set traces. In each case, the new lease-aware preload gate suppresses the expensive serialized preload on the first step while preserving the recorded selected manifest, reducing total latency by roughly 3.23x-3.24x relative to the recorded preload-heavy baseline.
