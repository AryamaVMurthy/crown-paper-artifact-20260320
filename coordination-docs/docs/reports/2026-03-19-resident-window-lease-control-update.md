# Resident-Window Lease Control Update

**Date:** March 19, 2026

## What changed
- Added explicit residency-age tracking to `WarmStageState` and runtime snapshots.
- Propagated warm-state aging through the live stream evaluator so lease age advances between requests.
- Added lease metadata to resident-window recommendations:
  - `lease_action`
  - `lease_margin_ms`
  - `lease_horizon_requests`
  - `reuse_horizon_requests`
- Surfaced selected-stage resident decisions in live step reports.
- Kept the resident-window policy direction unchanged:
  - `cold_then_warm`
  - `preloaded_warm`
  - lease-aware gating between them

## What was verified
Targeted tests now pass:
- `tests.test_warm_set_scheduler`
- `tests.test_resident_window_controller`
- `tests.test_live_scheduler_streams`
- `scripts.tests.test_run_gemma1b_resident_window_scheduler`
- `scripts.tests.test_run_hierarchical_cache_scheduler`

The new test coverage checks:
- warm-state aging across stream steps
- reset clearing warm state
- lease actions for young vs old warm states
- report serialization of lease metadata
- interleaved comparison output file creation

## What was attempted live
A pressure-heavy interleaved comparison between cache-aware and cache-oblivious mixed-stream policies was started after the lease-age fix. The run did not produce a trustworthy completed live result in this environment and was stopped rather than treated as evidence.

## What remains uncertain
- Whether the lease-aware age propagation improves live mixed-stream speedup on actual device runs.
- Whether a pressure-heavy lease scenario produces a measurable gain over the existing cache-aware policy.

## Next step
Run a device-backed lease-pressure comparison in a working live environment before touching the manuscript. If that run does not improve latency or stability, keep the lease model as a cleaner control-plane refinement and do not promote it as a new headline result.

