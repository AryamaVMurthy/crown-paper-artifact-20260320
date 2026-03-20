# Heterogeneous Paper Phase Progress

Date: `2026-03-18`

## Goal

Track which prior experiment stages now properly complement the heterogeneous/cache/scheduling paper, what was added in this batch, and which experiment phases are still missing if the paper is to be strengthened further.

## What now complements the paper well

These experiment families are now directly paper-suitable:

1. live scheduler versus bounded strong baselines
2. cache-state sweeps on retained CPU/NPU lanes
3. Gemma1B CPU resident-window service optimization surface
4. true-reset and stream-level scheduler evidence
5. FastVLM visual-budget control
6. heterogeneous ownership classification
7. heterogeneous stage decomposition with validation-overhead share
8. backend/state win-region synthesis
9. resident-window scheduler ablation synthesis
10. reset/thermal robustness synthesis that separates direct live state effects from modeled warm-cache headroom
11. repeated backend/state closure where retained repeats exist
12. simulator error decomposition by stage/source family
13. direct resident-window drift synthesis from long request windows
14. bounded VTCM-aware scheduling ablation synthesis
15. scheduler-relevant simulator bucket decomposition
16. mixed-stream pressure stability from repeated default holdout
17. retained scheduler ablation from repeated warmset holdouts
18. broader stream-level drift stability
19. bounded NPU-pressure avoidance evidence for multimodal RAG

## What this batch added

### 1. Retained evidence policy

Created:
- [2026-03-18-paper-evidence-policy.md](/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-paper-evidence-policy.md)

Effect:
- primary paper surfaces are now explicitly gated against incomplete, unsupported, `NaN`, and degenerate rows
- repeated evidence is preferred over weaker single-run points

### 2. Heterogeneous win-region matrix

Created:
- [2026-03-18-heterogeneous-win-region-matrix.md](/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-heterogeneous-win-region-matrix.md)

Effect:
- the next experiment phases are now bounded to paper-relevant workload/backend/state cells

### 3. Live heterogeneous decomposition report

Created or refreshed:
- [heterogeneous_stage_decomposition_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/heterogeneous_stage_decomposition_20260318/report.md)
- [2026-03-18-heterogeneous-stage-decomposition.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-heterogeneous-stage-decomposition.md)

Effect:
- `voice_assistant` best pattern remains `cpu->npu`
- `multimodal_rag` best pattern remains `npu->cpu->npu`
- `vlm_one_shot` remains `cpu`
- validation-overhead share is now explicitly measured and paper-usable

### 4. Paper asset pipeline upgrades

Updated generator:
- [generate_sm8750_cases_latex_assets.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/generate_sm8750_cases_latex_assets.py)

New retained assets:
- [heterogeneous_ownership_summary.csv](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/figures/heterogeneous_ownership_summary.csv)
- [heterogeneous_decomposition.csv](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/figures/heterogeneous_decomposition.csv)
- [resident_window_speedups.csv](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/figures/resident_window_speedups.csv)

### 5. Paper revision

Updated:
- [main.tex](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex)
- [main.pdf](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.pdf)

Effect:
- added a heterogeneous ownership/decomposition subsection
- added a retained ownership/decomposition winner table
- replaced the weak smart-preload figure with the stronger Gemma1B resident-window speedup figure

### 6. Backend win-region synthesis

Created:
- [backend_win_region_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/backend_win_region_20260318/report.md)
- [2026-03-18-backend-win-region-synthesis.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-backend-win-region-synthesis.md)

Paper asset:
- [backend_win_regions.csv](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/figures/backend_win_regions.csv)

Effect:
- the paper now has a retained synthesized backend/state story instead of scattered cold/warm/reset claims
- `vlm_one_shot` is now explicitly identified as state-dependent: CPU wins cold-cache, NPU wins warm-cache and true-reset in the retained artifacts

### 7. Resident-window ablation synthesis

Created:
- [resident_window_ablation_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_window_ablation_20260318/report.md)
- [2026-03-18-resident-window-ablation.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-window-ablation.md)

Effect:
- the paper now has an explicit mechanism-level conclusion for the strongest cache result
- on the retained Gemma1B CPU service surface, lazy `cold_then_warm` beats serialized preload-inclusive `preloaded_warm` for every measured request window
- this strengthens the scheduler story by supporting reuse-aware warm-window opening without overstating preload

### 8. Reset and thermal robustness synthesis

Created:
- [reset_thermal_robustness_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/reset_thermal_robustness_20260318/report.md)
- [2026-03-18-reset-thermal-robustness.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-reset-thermal-robustness.md)

Effect:
- the paper now has a clean robustness surface that distinguishes direct live warm/reset evidence from modeled hardware-profile headroom
- `vlm_one_shot` direct isolated warm-state remains CPU-best, while `true_reset` flips narrowly to `npu_only`
- the larger `npu_only` VLM win belongs to the modeled warm-cache headroom surface, not to the direct live warm-state study
- `voice_assistant` remains `heterogeneous_cpu_npu` under direct warm-state and modeled thermal pressure

### 9. Repeated backend/state closure

Created:
- [repeated_backend_state_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/repeated_backend_state_20260318/report.md)
- [2026-03-18-repeated-backend-state-closure.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-repeated-backend-state-closure.md)

Effect:
- the strongest state-dependent backend claims now have repeated-run closure where retained live repeats exist
- `vlm_one_shot` repeated direct `warm_cache` stays `cpu`
- `vlm_one_shot` repeated direct `true_reset` flips to `npu_only`
- `voice_assistant` repeated direct `warm_cache` stays `heterogeneous_cpu_npu`
- the repeated-state matrix is now fully closed for the retained workload set

### 10. Simulator error decomposition

Created:
- [simulator_error_decomposition_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/simulator_error_decomposition_20260318/report.md)
- [2026-03-18-simulator-error-decomposition.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-simulator-error-decomposition.md)

Effect:
- the simulator section now has a bounded explanation for why ranking is strong while scalar stage prediction is weak
- all `3/3` retained workload-comparison directions are preserved
- all `3/3` retained workloads keep the same selected winner across `4` configured robustness scenarios
- the largest remaining scalar error is concentrated in FastVLM live-workload proxy stages and retrieval-stage modeling rather than being uniform across every stage family

### 11. Resident-window drift synthesis

Created:
- [resident_window_drift_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_window_drift_20260318/report.md)
- [2026-03-18-resident-window-drift.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-window-drift.md)

Effect:
- the paper now has a direct request-index stability surface for the strongest retained cache-resident service result
- after warm-up, both warm resident modes remain effectively flat across the retained long windows
- this strengthens the claim that the `16.05x` resident-window gain is not just a front-loaded artifact

### 12. VTCM-aware scheduling ablation

Created:
- [vtcm_aware_ablation_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/vtcm_aware_ablation_20260318/report.md)
- [2026-03-18-vtcm-aware-ablation.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-vtcm-aware-ablation.md)

Effect:
- the paper now has a bounded hardware-aware VTCM conclusion instead of leaving VTCM as a loose microknob
- retained pipeline-level profile search does not show VTCM changing manifest choice
- retained warm-cache VLM and direct Gemma1B NPU results do show VTCM changing the preferred profile family or direct lane setting
- this supports using VTCM as a secondary profile refinement inside already-good NPU warm-cache regions, not as a first-order manifest-selection lever

### 13. Simulator bucket decomposition

Created:
- [simulator_bucket_decomposition_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/simulator_bucket_decomposition_20260318/report.md)
- [2026-03-18-simulator-bucket-decomposition.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-simulator-bucket-decomposition.md)

Effect:
- the simulator discussion now uses scheduler-relevant buckets instead of only generic source families
- support-feasibility contributes zero residual error on the retained measured bundle
- state-sensitive FastVLM proxy lanes remain the dominant scalar error bucket
- retrieval/transfer is the next-largest bounded bucket
- queue and thermal pressure perturb latency modestly but keep retained winners stable

### 14. Mixed-stream pressure stability

Created:
- [mixed_stream_pressure_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_stream_pressure_20260318/report.md)
- [2026-03-18-mixed-stream-pressure.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-mixed-stream-pressure.md)

Effect:
- the paper now has repeated mixed-stream evidence that the retained heterogeneous winners stay stable under pressure
- `multimodal-rag-mixed-cpu`, `vlm-one-shot-cpu-small`, and `voice-assistant-hybrid-small` remain unchanged across all 3 repeated runs of the default stream
- budgeted warmset preserves the same choices but does not improve latency
- serialized preload also preserves the same choices and remains substantially slower

### 15. Scheduler ablation closure

Created:
- [scheduler_ablation_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/scheduler_ablation_20260318/report.md)
- [2026-03-18-scheduler-ablation.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-scheduler-ablation.md)

Effect:
- the paper now has a bounded policy-ablation result across two repeated stream families
- budgeted warmset helps only in `voice_repeat_hot`
- budgeted warmset is slightly worse in `mixed_default`
- serialized preload loses badly in both retained repeated holdouts while preserving the same manifest choices

### 16. Stream-level drift stability

Created:
- [stream_drift_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/stream_drift_20260318/report.md)
- [2026-03-18-stream-drift.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-stream-drift.md)

Effect:
- the paper now has stream-level drift evidence outside the Gemma1B resident-window surface
- mixed-stream RAG and voice winners stay stable across base, refresh, and repeated holdout artifacts
- the larger measured drift is concentrated in VLM latency magnitude, not backend flips

### 17. Bounded NPU-pressure avoidance

Created:
- [npu_pressure_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/npu_pressure_20260318/report.md)
- [2026-03-18-npu-pressure.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-npu-pressure.md)

Effect:
- the paper now has bounded pressure-aware evidence beyond VTCM refinement
- `multimodal-rag-mixed-cpu` remains preferred over the more accelerator-heavy mixed-GPU lane
- the measured-bundle and repeated mixed-stream artifacts both preserve that choice

## Verification in this batch

Executed:

```bash
python3 -m unittest scripts.tests.test_run_live_device_heterogeneous_stage_decomposition -v
python3 -m unittest scripts.tests.test_generate_sm8750_cases_latex_assets -v
python3 scripts/run_live_device_heterogeneous_stage_decomposition.py \
  --output-dir docs/reports/heterogeneous_stage_decomposition_20260318
python3 scripts/generate_sm8750_cases_latex_assets.py \
  --output-dir docs/papers/sm8750_cases_20260316/figures
python3 -m unittest scripts.tests.test_build_backend_win_region_report -v
python3 scripts/build_backend_win_region_report.py \
  --output-dir docs/reports/backend_win_region_20260318
python3 -m unittest scripts.tests.test_build_resident_window_ablation_report -v
python3 scripts/build_resident_window_ablation_report.py \
  --output-dir docs/reports/resident_window_ablation_20260318
python3 -m unittest scripts.tests.test_build_reset_thermal_robustness_report -v
python3 scripts/build_reset_thermal_robustness_report.py \
  --output-dir docs/reports/reset_thermal_robustness_20260318
python3 -m unittest scripts.tests.test_build_repeated_backend_state_report -v
python3 scripts/build_repeated_backend_state_report.py \
  --output-dir docs/reports/repeated_backend_state_20260318
python3 -m unittest scripts.tests.test_build_simulator_error_decomposition_report -v
python3 scripts/build_simulator_error_decomposition_report.py \
  --output-dir docs/reports/simulator_error_decomposition_20260318
python3 -m unittest scripts.tests.test_build_resident_window_drift_report -v
python3 scripts/build_resident_window_drift_report.py \
  --output-dir docs/reports/resident_window_drift_20260318
python3 -m unittest scripts.tests.test_build_vtcm_aware_ablation_report -v
python3 scripts/build_vtcm_aware_ablation_report.py \
  --output-dir docs/reports/vtcm_aware_ablation_20260318
python3 -m unittest scripts.tests.test_build_simulator_bucket_decomposition_report -v
python3 scripts/build_simulator_bucket_decomposition_report.py \
  --output-dir docs/reports/simulator_bucket_decomposition_20260318
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

Result:
- new and updated tests passed
- live decomposition rerun passed
- paper asset regeneration passed
- PDF rebuilt successfully
- final page count: `11`

Visual check:
- [tcad11-resident-05.png](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/tcad11-resident-05.png)

## What still remains if we continue the full strengthening plan

The next meaningful phases are:

1. reuse-aware resident-window scheduler evaluation against explicit ablations
2. direct live-state closure for the remaining missing cell family: completed on March 18 with repeated hot-stream and reset-heavy RAG runs
3. true NPU contention-aware scheduling evidence beyond the current bounded VTCM/profile refinement result
4. broader measured thermal-drift evidence outside the Gemma1B CPU resident-window surface
5. additional live heterogeneous pressure experiments if we want a stronger queue/thermal scheduling story than the measured-bundle scenario surface

## Additional closure in this batch

The retained reset-heavy voice stream is now promoted into the paper-supporting evidence base:

- [voice_reset_stream_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_reset_stream_20260318/report.md)
- [2026-03-18-voice-reset-stream.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-voice-reset-stream.md)

Effect:
- `voice_assistant true_reset` is no longer a missing repeated-state cell in the retained matrix
- the stable manifest remains `voice-assistant-hybrid-small`
- all retained reset-step regret is `0.0`
- the retained repeated live-state matrix is now complete for `vlm_one_shot`, `voice_assistant`, and `multimodal_rag`

## Current bounded conclusion

The paper is stronger now because the heterogeneous claim is no longer just “hybrid happened to win.” It now has:
- retained ownership patterns,
- measured decomposition,
- explicit validation-overhead composition,
- a first-class resident-window speedup surface that emphasizes the strongest retained cache result,
- a retained backend/state win-region synthesis showing where CPU, heterogeneous CPU/NPU, and NPU win,
- and a mechanism-level resident-window ablation showing that lazy warm-window opening is better than serialized preload on the retained CPU service surface.
