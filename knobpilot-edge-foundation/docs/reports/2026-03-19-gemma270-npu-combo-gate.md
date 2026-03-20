# Gemma270 NPU HTP+VTCM Combo Gate

Date: 2026-03-19

## Backed measured surface

The retained `gemma270.npu` HTP+VTCM joint sweep reports a strong combo surface:

- baseline: `default, 0 MB`
- best combo: `burst, 0 MB`
- best speedup vs baseline: `6.30182575466548x`

The sweep rows show the largest gap is between the default HTP mode and the burst mode, with VTCM remaining a secondary refinement on top of the already strong burst mode.

## Mechanism update

The resident-window scheduler already understands NPU HTP and VTCM curves. The same-direction extension now has an explicit unit test that proves the combo surface is selected as:

- `LITERT_LM_QNN_HTP_PERFORMANCE_MODE=burst`
- `LITERT_LM_QNN_VTCM_SIZE_MB=0`

for a `gemma270.npu` stage when the backed combo bank is present.

## Why this matters

This gives the paper a stronger hardware-looking NPU refinement story:

- phase ownership is still the main control-plane choice
- HTP mode is the first-order NPU execution knob
- VTCM remains the secondary local-memory refinement

## Verification

- `tests.test_warm_set_scheduler`
- `py_compile` on the touched scheduler and test files

