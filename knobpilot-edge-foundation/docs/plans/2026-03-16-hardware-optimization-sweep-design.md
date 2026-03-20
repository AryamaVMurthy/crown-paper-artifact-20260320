# Hardware Optimization Sweep Design

Date: 2026-03-16

## Goal

Extend the current KnobPilot evidence base with hardware-focused tuning studies that are honest about provenance:

- a real live-device CPU thread sweep for the existing `gemma270.cpu` LiteRT-LM lane
- a simulator-backed hardware profile sweep for documented LiteRT/QNN levers that are not yet exposed or recompiled in the current Android binary

## Scope

This slice does not claim new backend support. It adds structured evidence about how already-supported hardware/runtime knobs shift latency, memory, and transfer costs.

Included:

- measured `num_cpu_threads` sweep on device for `gemma270.cpu`
- derived before/after speedups against a baseline thread count
- checked-in JSON/Markdown/HTML artifacts
- simulator-side hardware profiles for:
  - CPU thread scaling
  - cache reuse / warm initialization
  - zero-copy / lower transfer overhead
  - Qualcomm HTP performance mode families
- integration of the hardware profile sweep into repo reports

Excluded:

- claims that unmeasured hardware profiles are measured
- GPU tuning claims for broken LLM/VLM GPU paths
- rebuilding the Android runtime unless a later slice explicitly takes that on

## Design

### 1. Live measured CPU thread sweep

Add a standalone script that:

- runs `gemma270.cpu` on the connected SM8750 device
- varies `--num_cpu_threads` over a bounded set
- captures response validity, latency, and logs per run
- fails fast if any thread setting produces invalid output

Why this first:

- the current binary already exposes `--num_cpu_threads`
- it produces real device evidence without a heavy rebuild
- it gives a grounded measured hardware knob that can calibrate future simulator work

### 2. Hardware profile sweep

Add a separate hardware-profile layer on top of the existing exhaustive app/model knob sweep.

Profiles stay explicit and provenance-tagged:

- `measured_cpu_threads_*` profiles come from the live device sweep
- `doc_modeled_*` profiles come from LiteRT/LiteRT-LM/Qualcomm documented mechanisms and the checked-in runtime code

Planned hardware profiles:

- CPU thread profiles for CPU stages
- cache-hot profiles for lower cold-start penalties
- zero-copy / transfer-reduction profiles for multi-stage handoff costs
- Qualcomm HTP profiles such as `burst`, `balanced`, and `sustained_high_performance`

These profiles are applied as an additional layer to already-feasible workload manifests rather than exploding the main discrete model variant catalog.

### 3. Reporting

Produce two report families:

- `gemma270_cpu_thread_sweep_<date>` for measured device data
- `knobpilot_hardware_profile_sweep_<date>` for modeled hardware-profile results

Every report must state:

- whether data is measured or modeled
- baseline used for speedups
- workload/stage coverage
- concrete best-profile selections and penalties/gains

## Error handling

- If `adb` is unavailable or no device is connected, the live sweep errors out with remediation.
- If any thread-count run returns invalid model output, the run fails and reports the offending thread count and log path.
- If a hardware profile lacks provenance metadata, report generation fails.

## Testing

- unit tests for CPU thread sweep summary/report generation
- unit tests for hardware profile application and summary generation
- script smoke tests for both new CLIs

## Acceptance

This slice is complete when:

- live CPU thread sweep runs on the current device and emits artifacts
- hardware profile sweep emits structured artifacts tied to explicit provenance
- docs link to both artifact sets
- full repo tests pass after the changes
