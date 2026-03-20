# VTCM-Aware Ablation

Date: `2026-03-18`

## Goal

Check whether VTCM should be treated as a scheduler-visible choice rather than only as an isolated NPU microknob.

## Primary artifact

- [report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/vtcm_aware_ablation_20260318/report.md)

## Retained conclusion

The retained data supports a bounded VTCM claim, not a broad one:

- VTCM does **not** change the chosen manifest on the retained pipeline-level profile surfaces.
- It does change the winning profile family inside those same manifest regions.
- The strongest direct device-side VTCM gain is still the isolated Gemma1B NPU lane:
  - `8 MB` beats `0 MB` by `1.285x`
- On retained warm-cache VLM, the best profile moves from `doc_modeled_cache_hot` to `measured_npu_vtcm_8mb`, improving the warm-cache headroom bound from `19.28x` to `20.56x`.

## Paper impact

This strengthens the hardware-aware scheduler story in a constrained way:

- VTCM should be treated as a secondary profile-selection refinement inside already-good NPU warm-cache regions,
- not as a first-order manifest-selection lever on the retained workloads.
