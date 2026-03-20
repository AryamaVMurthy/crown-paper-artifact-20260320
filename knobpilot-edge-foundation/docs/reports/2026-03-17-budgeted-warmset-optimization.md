# Budgeted Warmset Optimization

Date: `2026-03-17`

## Goal

Recover the regression introduced by serialized manifest-level preload execution in the warm-set scheduler and document the measured end-to-end effect on retained live-device streams.

## Root Cause

The original warm-set preload path executed full future workload manifests through `run_manifest_pipeline(...)`, then added that cost directly into stream latency. On retained streams, that preload cost dominated any saved warm-start benefit.

Measured negative baseline before this fix:

- `voice_repeat_hot`
  - cache-aware scheduler: `3856.443 ms`
  - naive warmset with serialized preload: `12520.675 ms`
  - slowdown: `3.247x`
- `default`
  - cache-aware scheduler: `28616.297 ms`
  - naive warmset with serialized preload: `37798.040 ms`
  - slowdown: `1.321x`

Evidence:

- [voice warmset v2 report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_voice_repeat_hot_warmset_pair_v2_20260317/report.json)
- [default warmset v2 report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_default_warmset_pair_v2_20260317/report.json)

## Implemented Optimization

I added a guarded preload execution policy in [live_scheduler_streams.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/live_scheduler_streams.py) with three rules:

1. Unbudgeted preload policies remain explicit and always execute.
2. Budgeted preload policies estimate the future manifest cost before executing preload.
3. A preload is skipped when either:
   - the estimated warm value is below a minimum threshold, or
   - the estimated preload cost exceeds `warm_value_ms * threshold_ratio`.

Current tuned policy:

- `preload_min_warm_value_ms = 500.0`
- `preload_cost_threshold_ratio = 0.5`

Interpretation:

- only preload when the expected warm benefit is large enough,
- and only when serialized preload cost is comfortably below that benefit.

## Verification

Code verification:

- `python3 -m unittest tests.test_live_scheduler_streams tests.test_warm_set_scheduler tests.test_live_scheduler_baselines tests.test_knobpilot_foundation -v`
- result: `28/28` passing

Live-device verification:

- focused stream comparison:
  - [voice warmset v4 report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_voice_repeat_hot_warmset_budgeted_v4_20260317/report.json)
- focused stream holdout:
  - [voice holdout report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_voice_repeat_hot_warmset_budgeted_holdout_20260317/holdout_report.json)
- mixed stream comparison:
  - [default warmset v4 report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_default_warmset_budgeted_v4_20260317/report.json)
- mixed stream holdout:
  - [default holdout report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_default_warmset_budgeted_holdout_20260317/holdout_report.json)
- cache-aware oracle check:
  - [default oracle report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_default_cacheaware_oraclecheck_20260317/report.json)

## Measured Results

### Voice Repeat Hot Holdout (`3` repeats)

- cache-aware mean: `3894.493 ms`
- naive serialized warmset mean: `12746.459 ms`
- budgeted warmset mean: `3873.215 ms`

Derived speedups:

- budgeted vs naive serialized warmset: `3.291x`
- budgeted vs cache-aware baseline: `1.005x`

Interpretation:

- the guarded policy removes the preload regression completely on the repeated voice stream,
- and lands effectively at the cache-aware baseline, with a small measured edge in this holdout.

### Mixed Default Holdout (`3` repeats)

- cache-aware mean: `28521.103 ms`
- naive serialized warmset mean: `37729.627 ms`
- budgeted warmset mean: `28555.189 ms`

Derived speedups:

- budgeted vs naive serialized warmset: `1.321x`
- budgeted vs cache-aware baseline: `0.999x`

Interpretation:

- the guarded policy again removes the preload regression,
- but does not produce a meaningful improvement over the already-strong cache-aware baseline on the retained mixed stream.

### Oracle Boundary

The retained cache-aware baseline remains step-optimal on the default stream:

- total regret: `0.0 ms`
- every step matched the measured oracle best manifest

That means no honest scheduler-only change should be claimed as a strong win over the current baseline for this retained manifest set.

## What Actually Improved

The real system improvement is:

- from an unsafe warm-set policy that eagerly executed expensive serialized preloads,
- to a guarded warm-set policy that executes preload only when the modeled value justifies the cost.

This gives a real measured speedup over the broken warm-set implementation:

- `3.291x` on `voice_repeat_hot`
- `1.321x` on `default`

## Bounded Claim

What is supported:

- the budgeted warm-set policy is a correct and useful fix for serialized preload regressions,
- it preserves the warm-set planning machinery,
- and it restores stream performance to baseline territory while avoiding the previous blow-up.

What is not supported:

- a strong win over the existing cache-aware baseline on the retained mixed-stream suite,
- because the baseline is already oracle-matching there.

## Next Best Path

If we want a materially stronger speedup beyond the current cache-aware baseline, the next required change is not more manifest-level preload heuristics. It is a cheaper stage-level warmup primitive with explicit state propagation, so the scheduler can warm a model without replaying an entire future workload.
