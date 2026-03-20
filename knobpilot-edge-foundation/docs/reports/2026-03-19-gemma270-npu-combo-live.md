# Gemma270 NPU Combo Sweep, 2026-03-19

This note records the live `gemma270.npu` combo sweep that strengthens the paper's bounded NPU refinement story without changing its direction.

## Setup

- workload: retained 2-token Gemma270 NPU path
- baseline: `LITERT_LM_QNN_HTP_PERFORMANCE_MODE=default`, `LITERT_LM_QNN_VTCM_SIZE_MB=0`
- sweep axes:
  - `HTP = default, burst`
  - `VTCM = 0 MB, 8 MB`

## Results

| HTP | VTCM (MB) | Latency (ms) | Speedup vs default+0 MB |
| --- | ---: | ---: | ---: |
| default | 0 | 305.626 | 1.000x |
| default | 8 | 285.305 | 1.071x |
| burst | 0 | 56.399 | 5.419x |
| burst | 8 | 49.480 | 6.177x |

## Interpretation

- `burst` is the dominant NPU-side lever on this retained lane.
- `8 MB` VTCM adds a smaller but real gain inside the best HTP mode.
- The best live point is `burst+8 MB`, which is `6.176758x` faster than `default+0 MB`.
- This is a bounded refinement inside the existing resident-window / phase-ownership story, not a new manifest family.

## Backing

The data come from:
- `/home/aryamavmurthy/work/multiagent-heterogenous/tmp/gemma270_npu_combo_live_20260319/report.json`

The run passed and the report recorded `status = pass`.
