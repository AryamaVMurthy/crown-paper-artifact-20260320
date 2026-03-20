# 2026-03-18 Hierarchical Cache Scheduler

Implemented framework pieces:
- [cache_opportunity_profiler.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/cache_opportunity_profiler.py)
- [hierarchical_cache_scheduler.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/hierarchical_cache_scheduler.py)
- [run_hierarchical_cache_scheduler.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_hierarchical_cache_scheduler.py)

Tests:
- [test_cache_opportunity_profiler.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_cache_opportunity_profiler.py)
- [test_hierarchical_cache_scheduler.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_hierarchical_cache_scheduler.py)
- [test_run_hierarchical_cache_scheduler.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_hierarchical_cache_scheduler.py)

## Goal

Turn the strongest measured cache-aware result into a real framework entrypoint instead of leaving it as an isolated benchmark script.

The resulting hierarchy is:
- `mixed_manifest` for bounded canonical VLM / voice / RAG streams
- `resident_window` for repeated same-model `gemma1b.cpu` service windows when the measured opportunity exceeds a configurable promotion threshold

## Measured opportunity profile

The profiler loads measured first-order opportunities from checked-in reports only.

Current retained high-leverage rows:

| category | stage_id | best speedup | source |
| --- | --- | --- | --- |
| `cpu_cache` | `gemma1b.cpu` | `8.389624x` | [gemma1b_cpu_cache_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json) |
| `cpu_threads` | `gemma1b.cpu` | `3.746212x` | [gemma1b_cpu_thread_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json) |
| `npu_vtcm` | `gemma1b.npu` | `1.285257x` | [gemma1b_npu_vtcm_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json) |
| `service_window` | `gemma1b.cpu` | `16.227839x` best measured warm-service point | [gemma1b_cpu_service_optimization_surface_20260317/surface.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_service_optimization_surface_20260317/surface.json) |

Current retained weak rows:
- `voice_assistant` whole-workload warm-state: too small and unstable to promote
- `vlm_one_shot` whole-workload warm-state: weak or negative
- mixed online scheduler branches: low-single-digit or pass-rate-degraded

## Scheduler behavior

Input:
- `workflow_kind`
- `request_count`
- `repeated_stage_id`
- `num_cpu_threads`
- `min_resident_window_speedup`

Decision rule:
1. Load the measured cache-opportunity profile.
2. If the request is a repeated service window and the measured resident-window opportunity for the repeated stage exceeds the configured threshold, dispatch to `ResidentWindowController`.
3. Otherwise stay on the bounded mixed manifest scheduler path.

This is calibration-driven:
- no hardcoded speedup constants
- no synthetic fallback values
- routing is determined by measured report surfaces only

## Fresh live validation

Fresh live repeated-window validations:

| request_count | num_cpu_threads | selected policy | measured speedup vs nocache | measured speedup vs alternative | report |
| --- | --- | --- | --- | --- | --- |
| `8` | `8` | `cold_then_warm` | `8.996351x` | `1.123017x` | [gemma1b_resident_window_scheduler_req8_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_resident_window_scheduler_req8_20260318/report.md) |
| `16` | `8` | `cold_then_warm` | `9.611909x` | `1.056058x` | [hierarchical_cache_scheduler_gemma_req16_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/hierarchical_cache_scheduler_gemma_req16_20260318/report.md) |
| `32` | `8` | `cold_then_warm` | `9.903430x` | `1.028906x` | [hierarchical_cache_scheduler_gemma_req32_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/hierarchical_cache_scheduler_gemma_req32_20260318/report.md) |

Interpretation:
- the live speedups remain large and repeat the same winning policy
- `cold_then_warm` remains better than `preloaded_warm` after preload cost is counted
- the fresh live numbers rise with the larger request window and remain far above the paper promotion threshold

## Rejected branches

These are still rejected as headline scheduler wins:
- [mixed_default_sparse_search_objselect_20260318/holdout_report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_sparse_search_objselect_20260318/holdout_report.json)
  - `cache_aware pass_rate = 1/3`
- [mixed_cache_pressure_objselect_20260318/holdout_report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_cache_pressure_objselect_20260318/holdout_report.json)
  - `cache_aware pass_rate = 2/3`
  - static baseline passes `3/3`

So the hierarchical scheduler should currently be pitched as:
- a strong cache-aware framework for repeated same-model service windows
- not yet a generic heavy-speedup mixed-stream online scheduler

## Clean integration direction

The narrowest future integration into the existing stream runner is:
- keep `eval/live_scheduler_streams.py` as the main orchestrator
- make the planner emit advisory signals for resident-window opportunities
- extract the resident-window execution helper from the current benchmark script
- invoke it only when the measured opportunity bank says the repeated stage and window size justify it

That would reuse the existing holdout/oracle/reporting layer without duplicating the whole runner.
