# Heterogeneous Win-Region Experiment Matrix

Date: `2026-03-18`

## Goal

Define the measured heterogeneous win-region matrix that the next experiment phases should close for the paper.

This matrix is not a promise to run every possible combination. It is a bounded map of:
- support-safe cells that already exist,
- high-value cells that need rerun or synthesis,
- unsupported cells that must stay out of primary claims,
- low-priority cells that should not consume paper space unless they strengthen the main scheduler story.

## Matrix axes

The paper-visible win-region is defined by these axes:

1. workload family
2. backend family
3. state regime
4. reuse distance
5. request burst length
6. prompt/output length bucket

## Workload families

Primary retained workloads:
- `voice_assistant`
- `multimodal_rag`
- `vlm_one_shot`

Primary service-window family:
- `gemma1b_cpu_resident_window`

## Backend families

Paper-relevant backend families:
- `cpu`
- `hybrid_npu`
- `heterogeneous_cpu_npu`
- `heterogeneous_npu_cpu_npu`

Secondary backend families:
- `gpu_assisted_retrieval`
- `npu_only` where retained and measured

Unsupported or non-retained families:
- unsupported GPU main-model lanes
- unsupported NPU-only lanes without retained quality closure

## State regimes

Primary state regimes:
- `cold start`
- `cold cache`
- `warm cache`
- `true reset`

Secondary regimes:
- `steady state`
- long-window drift / thermal progression

## Reuse distance buckets

Retained or planned buckets:
- reuse distance `1`
- reuse distance `2`
- reuse distance `4`
- reuse distance `8`
- reuse distance `16`
- reuse distance `32`
- reuse distance `64`

## Request burst length buckets

Relevant burst-length buckets:
- `1`
- `4`
- `8`
- `16`
- `24`
- `32`
- `48`
- `64`

## Prompt/output length buckets

Current paper-relevant buckets:
- short prompt / short output
- short prompt / bounded output
- VLM small visual budget
- VLM large visual budget

These remain bounded to currently retained manifest families rather than open-ended token sweeps.

## Cell status legend

- `already measured`
- `needs rerun`
- `unsupported`
- `low priority`

## Primary matrix

### `voice_assistant`

| backend family | state regime | reuse distance | burst length | status | note |
| --- | --- | --- | --- | --- | --- |
| `cpu` | `cold cache` | `1` | `1` | already measured | static CPU baseline retained |
| `heterogeneous_cpu_npu` | `cold cache` | `1` | `1` | already measured | retained best live baseline |
| `hybrid_npu` | `cold cache` | `1` | `1` | already measured | bounded candidate in live suite |
| `heterogeneous_cpu_npu` | `warm cache` | `1-8` | `4-8` | needs rerun | needed for stage-ownership + handoff robustness |
| `heterogeneous_cpu_npu` | `true reset` | `1-8` | `4-8` | needs rerun | needed for reset-sensitive hetero story |
| `cpu` vs `heterogeneous_cpu_npu` | `warm cache` | `1-16` | `8-16` | needs rerun | win-region comparison for scheduler story |

### `multimodal_rag`

| backend family | state regime | reuse distance | burst length | status | note |
| --- | --- | --- | --- | --- | --- |
| `heterogeneous_npu_cpu_npu` | `cold cache` | `1` | `1` | already measured | retained best live baseline |
| `heterogeneous_npu_gpu_npu` | `cold cache` | `1` | `1` | already measured | retained comparison candidate |
| `cpu` | `cold cache` | `1` | `1` | unsupported | excluded from retained live suite |
| `heterogeneous_npu_cpu_npu` | `warm cache` | `1-8` | `4-8` | needs rerun | needed for decomposition and win-region shape |
| `heterogeneous_npu_cpu_npu` vs `heterogeneous_npu_gpu_npu` | `warm cache` | `1-16` | `4-16` | needs rerun | needed for transfer/handoff comparison |
| `heterogeneous_npu_cpu_npu` | `true reset` | `1-8` | `4-8` | needs rerun | needed for robustness section |

### `vlm_one_shot`

| backend family | state regime | reuse distance | burst length | status | note |
| --- | --- | --- | --- | --- | --- |
| `cpu` | `cold cache` | `1` | `1` | already measured | retained best live baseline |
| `npu_only` | `cold cache` | `1` | `1` | already measured | retained comparison candidate |
| `cpu` vs `npu_only` | `warm cache` | `1-8` | `4-8` | needs rerun | needed to define VLM backend win region cleanly |
| `cpu` vs `npu_only` | `true reset` | `1-8` | `4-8` | needs rerun | needed to tie VLM to runtime-state section |
| `cpu` with reduced visual budget | `cold cache` | `1` | `1` | already measured | strong scheduler-visible knob |

### `gemma1b_cpu_resident_window`

| backend family | state regime | reuse distance | burst length | status | note |
| --- | --- | --- | --- | --- | --- |
| `cpu` | `cold cache` | `1` | `1` | already measured | nocache baseline |
| `cpu` | `warm cache` | `1` | `4-64` | already measured | resident-window service surface exists |
| `cpu` | `true reset` | `1` | `4-16` | needs rerun | needed to connect service window to reset robustness |
| `cpu` | `warm cache` | reuse distance `2-64` | `8-64` | needs rerun | needed for reuse distance vs speedup figure |

## Priority interpretation

### Highest priority

1. `voice_assistant` heterogeneity across `cold cache`, `warm cache`, and `true reset`
2. `multimodal_rag` ownership and transfer/handoff comparison between CPU retrieval and GPU retrieval
3. `vlm_one_shot` CPU vs NPU win-region under `cold cache`, `warm cache`, and `true reset`
4. `gemma1b_cpu_resident_window` reuse distance and burst-length sweep synthesis

### Medium priority

1. long-window drift overlays on the resident-window surface
2. VTCM-aware NPU comparisons for retained Gemma1B NPU lanes

### Low priority

1. flat HVX sweeps
2. unsupported backend families
3. GPU-first claims outside retrieval

## Explicit exclusions

The following matrix cells are out of scope for primary paper claims:

1. unsupported GPU main-model cells
2. unsupported or non-observable FastVLM NPU cache cells
3. incomplete long-window service probes
4. any cell whose measured output is incomplete, unsupported, `NaN`, or degenerate

## Next outputs required from this matrix

The next experiment phases should produce:

1. a clean heterogeneous ownership + decomposition report
2. a reuse distance versus speedup surface
3. a backend win-region figure for `voice_assistant`, `multimodal_rag`, and `vlm_one_shot`
4. a reset-state robustness table

## Checklist terms

This file intentionally includes the exact retained workload and regime terms for validation:
- `voice_assistant`
- `multimodal_rag`
- `vlm_one_shot`
- `cold cache`
- `warm cache`
- `true reset`
- `reuse distance`
