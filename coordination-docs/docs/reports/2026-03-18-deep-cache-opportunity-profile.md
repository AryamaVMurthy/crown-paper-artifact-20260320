# 2026-03-18 Deep Cache Opportunity Profile

This profiling pass focuses on already checked-in evidence from the execution workspace:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation`

## Top keepable opportunities

### 1. Repeated `gemma1b.cpu` resident-service windows

This is the only clearly large and stable cache-aware speedup source across the current artifact.

- repeated holdout:
  - source: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json`
  - `cold_then_warm` vs `nocache`: mean `11.023390x`
  - `preloaded_warm` vs `nocache`, including preload cost: mean `9.483848x`
- calibrated surface:
  - source: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_service_optimization_surface_20260317/surface.json`
  - best measured resident window:
    - `request_count=64`
    - `num_cpu_threads=8`
    - `best_preload_inclusive_speedup=16.050009x`

Why this matters:
- same-model reuse is dominating here
- cold model-load and cache-build cost dominate `nocache`
- this is the best candidate for an explicit resident-window scheduler or agent-to-agent same-model controller

### 2. `gemma1b.cpu` first-order knobs

These are strong enough to keep and should be inputs to the resident-window controller.

- source: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_knob_inventory_20260317/report.json`
- `cpu_cache`: `8.389624x`
  - best latency: `1428.670499 ms`
  - report: `docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json`
- `cpu_threads`: `3.746212x`
  - best latency: `1699.426631 ms`
  - report: `docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json`
- `npu_vtcm`: `1.285257x`
  - best latency: `72.496 ms`
  - report: `docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json`

Why this matters:
- cache and thread count are not micro-effects here
- they are large enough to justify a calibrated joint controller

### 3. `fastvlm.cpu` cache sweep, but only as a secondary candidate

- source: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/fastvlm_cpu_cache_sweep_20260317/report.json`
- best cache state: `warm_cache`
- `best_speedup_vs_baseline=1.332956x`
- `warm_vs_cold_speedup=1.115323x`

Why this is only secondary:
- whole-workload warm-state evidence does not support it
- see weak branches below

## Weak or noisy branches to avoid

### 1. `vlm_one_shot` warm-state scheduling

- source: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/fastvlm_warm_state_study_20260316/report.json`
- `vlm-one-shot-cpu-small`
  - `warm_total_speedup=0.962984x`
- `vlm-one-shot-npu-small`
  - `warm_total_speedup=1.001867x`

Interpretation:
- direct warm-state reuse is negligible or slightly negative at the workload level
- do not promote a generic VLM warm-cache scheduler from this evidence

### 2. `voice_assistant` warm-state scheduling

- source: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_assistant_warm_state_study_20260316/report.json`
- `voice-assistant-cpu-small`
  - `warm_total_speedup=1.017929x`
- `voice-assistant-hybrid-small`
  - `warm_total_speedup=0.991217x`
- `voice-assistant-npu-small`
  - `warm_total_speedup=0.999737x`

Interpretation:
- warm-state effects are too small to be a scheduler headline
- voice should not drive the cache-aware scheduling story

### 3. bounded online mixed-stream search

- `mixed_default`
  - summary: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_bounded_search_20260318/summary.json`
  - `speedup_vs_strongest_baseline=0.996590x`
- `mixed_cache_pressure`
  - summary: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_cache_pressure_bounded_search_20260318/summary.json`
  - `speedup_vs_strongest_baseline=1.017356x`
  - worse pass rate
- `rag_repeat_hot`
  - summary: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/rag_repeat_hot_bounded_search_20260318/summary.json`
  - `speedup_vs_strongest_baseline=0.998673x`
- `mixed_default_sparse_search`
  - summary: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_sparse_search_20260318/summary.json`
  - `speedup_vs_strongest_baseline=1.004191x`

Interpretation:
- current mixed-stream online scheduler revisions are not producing a strong retained win
- do not keep spending cycles on preload-style or generic warm-state policies without a new measured signal

### 4. explicit large mixed statics

- source: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_large_static_search_20260318/runs`
- current raw evidence:
  - `static_large_cpu_mix`: fails at `step-001-rag-cold`
  - `static_large_npu_mix`: fails at `step-001-rag-cold`

Interpretation:
- `gemma1b`-heavy mixed statics are not viable current winners on the bounded mixed stream

## Best next implementation direction

The next scheduler/framework iteration should be:

1. A calibrated `ResidentWindowController` for repeated `gemma1b.cpu` requests.
2. Joint decision variables:
   - `request_count`
   - `num_cpu_threads`
   - policy: `nocache`, `cold_then_warm`, `preloaded_warm`
3. Objective:
   - minimize total service-window latency
   - keep only rows with measured `speedup_vs_nocache >= 1.1x`
4. Scope:
   - agent-to-agent same-model reuse
   - repeated assistant backends that collapse to direct `gemma1b.cpu` service
5. Avoid:
   - generic VLM warm-state controller
   - voice-only warm heuristics
   - preload-family policies without executed-preload evidence

## Current blocker for fresh live reruns

A fresh rerun attempt on March 18, 2026 failed before workload execution because `adb` could not start a daemon in this session:

- error:
  - `could not install *smartsocket* listener: Operation not permitted`
- failed rerun target:
  - `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_cpu_cache_resident_service.py`

Next corrective action:
- restore working device/adb access
- then rerun `gemma1b.cpu` resident-service windows first, before any more mixed-stream tuning
