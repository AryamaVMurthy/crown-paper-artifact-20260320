# Backend Win-Region Synthesis

Date: `2026-03-18`

## Goal

Synthesize the retained backend/state winner regions into one paper-suitable surface instead of leaving them split across:
- live baseline suites,
- FastVLM warm-state studies,
- FastVLM true-reset studies,
- and the Gemma1B resident-window optimization surface.

## Generated artifact

- [backend_win_region_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/backend_win_region_20260318/report.md)

Paper asset:
- [backend_win_regions.csv](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/figures/backend_win_regions.csv)

## Retained win-region summary

- `vlm_one_shot`
  - `cold_cache`: `cpu`
  - `warm_cache`: `npu_only`
  - `true_reset`: `npu_only`
- `voice_assistant`
  - `cold_cache`: `heterogeneous_cpu_npu`
- `multimodal_rag`
  - `cold_cache`: `heterogeneous_npu_cpu_npu`
- `gemma1b_cpu_resident_window`
  - `warm_resident`: `cpu`
  - best retained preload-inclusive speedup: `16.050009x`

## Why this matters for the paper

This strengthens the heterogeneous scheduling story in a way the prior draft did not:

1. backend choice is workload-dependent
2. backend choice is also state-dependent
3. CPU and NPU are not competing in a single global ranking; the winning region shifts with runtime state

The cleanest example is `vlm_one_shot`:
- CPU is the retained winner in the cold-cache bounded live suite,
- but NPU narrowly wins the retained warm-cache and true-reset studies.

That means the paper can now argue for runtime-state-aware backend selection using a retained synthesized artifact rather than a scattered textual claim.

## Verification

Executed:

```bash
python3 -m unittest scripts.tests.test_build_backend_win_region_report -v
python3 scripts/build_backend_win_region_report.py \
  --output-dir docs/reports/backend_win_region_20260318
python3 -m unittest scripts.tests.test_generate_sm8750_cases_latex_assets -v
python3 scripts/generate_sm8750_cases_latex_assets.py \
  --output-dir docs/papers/sm8750_cases_20260316/figures
```

Result:
- builder tests passed
- retained report generated
- paper asset regeneration passed

## Remaining limitation

This is a retained synthesis phase, not a new repeated live win-region sweep. The next stronger phase would be repeated live backend/state sweeps for the highest-value cells in the matrix:
- `voice_assistant` under warm-cache and true-reset
- `multimodal_rag` under warm-cache and true-reset
- repeated `vlm_one_shot` CPU vs NPU under cold/warm/reset with more stream-local reuse buckets
