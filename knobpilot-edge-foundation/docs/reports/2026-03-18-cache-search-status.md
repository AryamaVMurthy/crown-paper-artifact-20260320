# 2026-03-18 Cache Search Status

## Keepable cache-aware wins

- `gemma1b_cpu_best_preload_window_vs_nocache`: `16.050009x`
  - source: [keep_only_cache_speedups_20260318/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/keep_only_cache_speedups_20260318/report.json)
  - interpretation: repeated Gemma1B CPU requests benefit strongly from a cache-resident service window with calibrated request-count and thread settings
- `gemma1b_cpu_cold_then_warm_vs_nocache`: `11.023390x`
  - source: [gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json)
  - interpretation: preserving CPU cache state across repeated Gemma1B requests gives a stable double-digit stream-level speedup
- `gemma1b_cpu_preloaded_warm_vs_nocache_including_preload`: `9.483848x`
  - source: [gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_holdout_20260317/holdout_report.json)
  - interpretation: even with one explicit preload charged into the total, the repeated Gemma1B CPU service stays far ahead of nocache
- `cpu_cache_best_point`: `8.389624x`
  - source: [gemma1b_cpu_cache_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json)
- `cpu_threads_best_point`: `3.746212x`
  - source: [gemma1b_cpu_thread_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json)
- `npu_vtcm_best_point`: `1.285257x`
  - source: [gemma1b_npu_vtcm_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json)

## Rejected stream-search branches

- `voice_repeat_hot`
  - `cache_aware`: `1992.426 ms`
  - `cache_oblivious`: `1990.590 ms`
  - `static`: `2002.566 ms`
  - verdict: reject; only `1.005x` vs static and slower than `cache_oblivious`
- `mixed_default`
  - [mixed_default_bounded_search_20260318/summary.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_bounded_search_20260318/summary.json)
  - verdict: reject; `0.996590x` vs strongest baseline
- `mixed_cache_pressure`
  - [mixed_cache_pressure_bounded_search_20260318/summary.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_cache_pressure_bounded_search_20260318/summary.json)
  - verdict: reject; `1.017356x` vs static but worse pass rate
- `mixed_default_sparse_search`
  - [mixed_default_sparse_search_20260318/summary.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_sparse_search_20260318/summary.json)
  - verdict: reject; `1.004191x` vs strongest baseline

## Large-manifest mixed search status

- [mixed_default_large_static_search_20260318](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_large_static_search_20260318)
- current raw evidence:
  - `static_large_cpu_mix`: failed at `step-001-rag-cold` in every completed run
  - `static_large_npu_mix`: failed at `step-001-rag-cold` in every completed run
  - `scheduler_support_cache_aware` and `scheduler_support_cache_oblivious` remain the only viable mixed-stream policies
- current interpretation:
  - explicit Gemma1B-heavy mixed-stream statics are not live-stable enough to keep as paper winners
  - the large stable speedups remain concentrated in repeated same-model Gemma1B CPU service windows, not in bounded mixed-stream online scheduling
