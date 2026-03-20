# Preload Gate Sweep Saturation

Date: `2026-03-19`

## Goal

Check whether the lease-gated preload branch can be strengthened further by tuning the preload thresholds rather than changing the paper direction.

## Search Space

Two replay sweeps were run over the recorded live scheduler traces:

- global gate tuning across the six replay traces
- policy-group gate tuning across `scheduler_support_warmset_budgeted` and `scheduler_support_warmset_preload`

The aggressive grouped sweep used:

- `queue_depth_values = {1, 2, 3}`
- `thermal_headroom_values = {0.0, 0.3, 0.55, 0.7}`
- `net_benefit_values = {0, 250, 500, 1000, 1500}`
- `cost_threshold_values = {0.0, 0.1, 0.25, 0.5, 0.75}`
- `warm_value_values = {0, 250, 500, 750, 1000}`

## Result

The sweep is saturated.

Best aggregate replay result:

- trace count: `6`
- best aggregate speedup: `1.716599x`
- total baseline latency: `124651.416529 ms`
- total counterfactual latency: `72615.319955 ms`
- suppressed preload count: `8`

Best config for both policy groups:

- `preload_min_queue_depth = 1`
- `preload_min_thermal_headroom = 0.0`
- `preload_min_net_benefit_ms = 0.0`
- `preload_cost_threshold_ratio = 0.0` to `0.5` depending on the report variant
- `preload_min_warm_value_ms = 0.0`
- `execute_preloads = True`

The more aggressive grid did not improve the aggregate beyond `1.716599x`.

## Interpretation

The replay traces already suppress all recorded preload work under the best gate setting. That means the current lease-gated preload branch is already at its practical ceiling for this trace set. Further speedup will not come from more preload-threshold tuning.

## Next Direction

To make the paper stronger in the same direction, the next viable technical lever is not more preload gating. The remaining same-direction candidates are:

- resident-window lease control on Gemma1B CPU service windows
- phase-ownership planning for hybrid CPU/NPU stage graphs
- a deeper handoff-aware state model for repeated heterogeneous streams

