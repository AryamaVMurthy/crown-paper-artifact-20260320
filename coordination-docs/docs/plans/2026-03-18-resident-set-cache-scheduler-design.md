# Resident-Set Cache Scheduler Design

**Date:** March 18, 2026

## Goal
Design a calibration-driven cache-aware scheduler for the SM8750 multimodal pipelines that explicitly reasons about CPU cache residency, NPU VTCM benefit, CPU thread benefit, and short-horizon multi-request reuse without hardcoded speedup constants.

## Core idea
The scheduler should not score manifests with fixed hand-tuned weights. It should:
- derive stage-level cache/rebuild benefit from measured warm/cold/reset surfaces
- derive profile benefit from measured CPU thread and NPU VTCM curves
- track a resident set across requests
- decide when to preserve or evict warm stages based on future expected reuse

## Scheduling formula
For candidate manifest `p` at stream step `t` and runtime state `s_t`:

`J(p, s_t) = L_base + L_transfer + L_rebuild - B_cache - B_vtcm - B_threads + lambda_mem * M_pressure`

Where each term is calibrated from measured data:
- `L_base`: simulator-estimated end-to-end latency from calibrated stage samples
- `L_transfer`: calibrated transfer / helper overhead
- `L_rebuild`: additional cold-cache / reset penalty from stage warm-state curves
- `B_cache`: expected latency reduction if a CPU or NPU stage remains resident
- `B_vtcm`: expected NPU latency reduction from VTCM profile selection
- `B_threads`: expected CPU latency reduction from thread-profile selection
- `M_pressure`: resident-set memory cost under the current memory headroom

## Multi-request extension
For multiple upcoming requests, the scheduler should approximate short-horizon future utility:

`U_t(p) = J(p, s_t) + sum_k P(r_{t+k} | Q_t) * Delta_future(p, r_{t+k}, s_t)`

This lets the scheduler prefer plans that open or preserve a useful resident window when reuse is likely.

## Keep/evict rule
For resident stage `m`:

`keep(m) iff B_future_cache(m) - lambda_mem * C_resident_mem(m) > 0`

`B_future_cache(m)` is derived from measured warm benefits and upcoming reuse.
`C_resident_mem(m)` is derived from tracked resident memory and headroom.

## Calibration sources
All scheduler parameters must come from measured artifacts:
- stage calibration samples from `eval.ingest.build_repo_measured_context`
- warm/cold/reset samples already fit into `HybridSimulator`
- measured CPU cache surfaces
- measured CPU thread curves
- measured NPU VTCM curves
- stream-level baseline/holdout results for tuning

No fixed score constants should remain in the new scheduler path.

## Runtime-state model
The scheduler should use:
- `warm_stage_states`
- `resident_memory_mb`
- `memory_headroom_mb`
- `queue_workload_ids`
- `upcoming_stage_ids`
- `bounded_slack_ms`
- `is_stream_reset`

Additional derived state:
- `reuse_distance_by_stage`
- `resident_value_by_stage`
- `profile_benefit_by_stage`

## Intended baselines
Compare against:
- current `SupportAwareScheduler`
- cache-oblivious stream policy
- static isolated-best
- budgeted warmset preload policy where retained

## Acceptance criteria
Keep only if:
- stream total latency improves on at least one retained family
- pass rate is not worse than current passing baseline
- mean regret does not regress materially
- selected decisions are explainable in terms of measured cache/VTCM/thread curves

## Novelty claim if successful
The retained novelty is a calibration-driven resident-set scheduler that jointly chooses manifest, residency action, and profile family using measured cache/VTCM/thread curves rather than fixed weights or broad knob search.
