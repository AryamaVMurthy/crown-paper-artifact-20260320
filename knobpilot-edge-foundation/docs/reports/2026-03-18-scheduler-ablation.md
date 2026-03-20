# March 18, 2026 Scheduler Ablation Closure

## What changed

I promoted the retained repeated warmset holdouts into a clean scheduler-ablation report:

- [scheduler_ablation_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/scheduler_ablation_20260318/report.md)

## Retained findings

Across the two repeated stream families:

- `voice_repeat_hot`:
  - cache-aware mean: `3894.493 ms`
  - budgeted warmset mean: `3873.2147 ms`
  - budgeted warmset speedup vs cache-aware: `1.0055x`
  - serialized preload speedup vs cache-aware: `0.3055x`

- `mixed_default`:
  - cache-aware mean: `28521.1026 ms`
  - budgeted warmset mean: `28555.1895 ms`
  - budgeted warmset speedup vs cache-aware: `0.9988x`
  - serialized preload speedup vs cache-aware: `0.7559x`

All policies in these retained holdouts keep step-level manifest choices stable; the difference is scheduling overhead, not manifest drift.

## Why it matters for the paper

This closes the scheduler-ablation phase in a bounded way:

- budgeted warmset is helpful only in the strongest positive hot-repeat family
- it is effectively neutral to slightly worse in the mixed default family
- serialized preload is consistently the wrong policy on the retained runtime path

That supports a tighter scheduler claim: preserve state when reuse is obvious, but do not treat preload-heavy warmset logic as a universal default.

## Verification

- `python3 -m unittest scripts.tests.test_build_scheduler_ablation_report scripts.tests.test_generate_sm8750_cases_latex_assets -v`
- `python3 -m py_compile scripts/build_scheduler_ablation_report.py scripts/tests/test_build_scheduler_ablation_report.py`
- `python3 scripts/build_scheduler_ablation_report.py --output-dir docs/reports/scheduler_ablation_20260318`
