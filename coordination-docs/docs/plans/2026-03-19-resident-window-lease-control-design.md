# Resident-Window Lease Control Design

**Date:** March 19, 2026

## Goal
Turn the current resident-window scheduler from a calibrated lookup into a lease-based control plane that explicitly manages state lifetime, renewal, and eviction using measured cache residency, runtime pressure, and reuse horizon signals on SM8750.

## Core idea
The current retained scheduler already knows about request count, CPU thread count, cache benefit, and warm-state preservation. The missing step is to make warm state a managed lease instead of a one-shot recommendation.

The upgraded controller should:
- attach a lease age to each warm stage
- renew or evict warm stages based on measured reuse horizon, queue depth, thermal headroom, and memory headroom
- prefer lazy warm-open when the measured warm window amortizes better than serialized preload
- preserve hot state across repeated windows only when the lease remains net-positive

## Why this is still the same paper direction
This does not introduce a new workload story. It keeps the paper centered on:
- resident-window control
- cache residency
- phase ownership
- transfer / handoff cost
- bounded NPU refinement

The only change is that the controller becomes a real runtime state machine rather than a static ranking helper.

## Control model
For a stage `m` at time `t`, the controller should reason about:
- `lease_age_ms(m, t)`: how long the stage has remained resident
- `reuse_horizon(m, t)`: expected near-term reuse from upcoming requests
- `renew_gain(m, t)`: expected benefit of keeping the lease open
- `evict_cost(m, t)`: memory and pressure cost of keeping the lease open

The basic decision is:

`keep_lease(m) iff renew_gain(m, t) - evict_cost(m, t) > hysteresis_margin`

where `renew_gain` comes from measured warm / resident surfaces and `evict_cost` comes from memory headroom, queue pressure, and thermal headroom.

## Runtime-state inputs
The design uses only state that already exists in the runtime model:
- `queue_depth`
- `thermal_headroom`
- `warm_stage_states`
- `preload_inflight_stage_ids`
- `upcoming_stage_ids`
- `resident_memory_mb`
- `memory_headroom_mb`
- `bounded_slack_ms`
- `is_stream_reset`

The warm stage state should carry:
- `stage_id`
- `warm_state`
- `residency_age_ms`
- optional `memory_mb`

## Expected outputs
The controller should emit:
- `recommended_policy`
- `lease_action` for each warm stage
- `lease_horizon_requests`
- `lease_margin_ms`
- `planned_preloads`
- `planned_evictions`
- `predicted_warm_stage_ids_after`

## Safety and honesty
This design does not claim new results yet. It is only justified if:
- the new controller improves repeated-window or mixed-stream latency on live runs
- pass rate is not worse than the current retained baseline
- the selected plan remains explainable through measured surfaces

## Evaluation target
The strongest likely gain is not another isolated warm-cache point; it is better live behavior when repeated requests or mixed streams would otherwise oscillate between keeping state and evicting it.

