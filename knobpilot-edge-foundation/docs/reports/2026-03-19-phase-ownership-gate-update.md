# Phase Ownership Gate Update

Date: 2026-03-19

## What changed

The resident-window scheduler now loads the retained backend win-region report as a first-class phase-ownership bank and uses it as an explicit gate before final manifest ranking.

## Backed evidence

The loaded bank contains 6 retained workload/state rows:

- `vlm_one_shot`:
  - `cold_cache` -> `cpu`
  - `warm_cache` -> `npu_only`
  - `true_reset` -> `npu_only`
- `voice_assistant`:
  - `cold_cache` -> `heterogeneous_cpu_npu`
- `multimodal_rag`:
  - `cold_cache` -> `heterogeneous_npu_cpu_npu`
- `gemma1b_cpu_resident_window`:
  - `warm_resident` -> `cpu`

The corresponding headline speedups remain the same retained live results already reported elsewhere:

- `2.286x` for the voice assistant heterogeneous path
- `1.268x` for the retained multimodal RAG heterogeneous path
- `16.050x` for the Gemma1B warm resident-window CPU path

## Mechanism

The scheduler now:

1. Derives a runtime state regime from warm/resident/reset state.
2. Looks up the workload/state row in the phase-ownership bank.
3. Restricts ranking to manifests whose backend family matches the backed winner family when a match exists.
4. Falls back explicitly, with a visible reason, when no matching manifest family exists.

This is a same-direction extension of the paper's resident-window / cache-residency / phase-ownership story.

## Verification

- `tests.test_sparse_horizon_controller`
- `tests.test_warm_set_scheduler`
- `py_compile` on the touched scheduler and test files

