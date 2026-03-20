# Gemma1B Large Workload Control-Plane Update

**Date:** March 19, 2026

## Goal

Make `Gemma1B` a first-class large-workload response-stage control target in the scheduler instead of letting it inherit the older secondary `Gemma270` NPU refinement path implicitly.

## What Changed

- Added an explicit `NPUComboBank` loader over the measured `HTP+VTCM` combo sweep reports.
- Validated that both `gemma1b.npu` and `gemma270.npu` combo surfaces are loaded as separate stages.
- Updated the resident scheduler so `gemma1b.npu` large response stages emit explicit combo-control metadata even when the measured combo surface is flat.
- Added a `large_workload_control` metadata block for large `Gemma1B` response-stage manifests.
- Verified that this metadata survives into the live-stream report layer.

## Backed Behavior

For the measured `Gemma1B` combo surface:

- best combo: `burst + 0 MB`
- best speedup vs baseline: `1.0x`
- interpretation: the scheduler should still surface the control decision explicitly, but it should not invent a gain where none exists

For a simulated `voice-assistant-npu-large` selection under the repo’s measured context, the scheduler now emits:

- `stage_tuning.gemma1b.npu.selected_htp_mode = burst`
- `stage_tuning.gemma1b.npu.selected_vtcm_size_mb = 0`
- `stage_tuning.gemma1b.npu.selected_npu_combo_speedup = 1.0`
- `stage_tuning.gemma1b.npu.selected_combo_surface_status = flat`
- `large_workload_control.response_stage_id = gemma1b.npu`
- `large_workload_control.npu_combo_active = true`

This is the correct same-direction behavior:

- the control plane becomes deeper and more explicit
- `Gemma1B` becomes a first-class response-stage target
- the scheduler remains honest about the currently flat combo surface

## Verification

- `python3 -m unittest tests.test_sparse_horizon_controller tests.test_warm_set_scheduler tests.test_live_scheduler_streams -v`
- `python3 -m py_compile scheduler/profile_gate.py scheduler/planner.py`

## Next Step

Use this explicit large-workload control path when reintroducing `Gemma1B` large lanes into live scheduler experiments behind bounded-quality gates. Only update the paper if the live closures produce stronger backed evidence than the current retained cases.
