# HTP Mode Sweep Design

Date: 2026-03-16

## Goal

Add an explicit Qualcomm HTP performance-mode control to the LiteRT-LM runtime and measure its impact on the already-verified NPU lanes.

## Rationale

The current checked-in LiteRT-LM Qualcomm path hardcodes `Burst` for NPU execution in `runtime/executor/qualcomm_npu_options.cc`. That leaves a real hardware-level lever unexplored:

- `burst`
- `sustained_high_performance`
- `high_performance`
- `balanced`
- low-power variants where meaningful

This is a stronger next step than inventing more simulator-only knobs because the device and model lanes are already verified and the change can be isolated to LiteRT-LM code without rebuilding LiteRT core.

## Scope

Included:

- explicit environment-controlled HTP mode selection in LiteRT-LM Qualcomm NPU option creation
- fail-fast validation for invalid values
- unit tests for mapping and error behavior
- Android binary rebuild for `litert_lm_advanced_main`
- bounded on-device sweep on the safe `gemma270.npu` lane

Excluded:

- silent fallback to default on invalid values
- claims about GPU improvements
- changes to LiteRT core dispatch libraries

## Design

### Control surface

Use an explicit environment variable:

- `LITERT_LM_QNN_HTP_PERFORMANCE_MODE`

Accepted values:

- `default`
- `burst`
- `sustained_high_performance`
- `high_performance`
- `power_saver`
- `low_power_saver`
- `high_power_saver`
- `low_balanced`
- `balanced`
- `extreme_power_saver`

Behavior:

- unset => keep existing default runtime behavior, which is currently `burst`
- valid value => apply that mode explicitly
- invalid value => fail with a clear error naming the environment variable and accepted values

### Integration point

Only patch `runtime/executor/qualcomm_npu_options.cc` and its tests first. All current NPU LiteRT-LM executors already flow through `CreateDefaultQualcommNpuLiteRtOptions()` / `ConfigureDefaultQualcommNpuLiteRtOptions()`, so this change will automatically affect:

- Gemma NPU paths
- FastVLM NPU paths that use the same binary
- vision/audio NPU executors using the same helper

### Measurement plan

Use `gemma270.npu` first because it is the safest current NPU lane.

Measure:

- `burst`
- `balanced`
- `sustained_high_performance`

Record:

- total latency
- exact-output validity
- logs per mode

Do not broaden to larger models until the safe lane is stable.
