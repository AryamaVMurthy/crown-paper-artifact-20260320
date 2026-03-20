# Gemma1B Large Workloads Scope

**Date:** March 19, 2026

## Scope

- `Gemma1B` is the primary target model for the next stage.
- `Gemma270` remains allowed only as a bounded secondary lane or control comparison.
- No paper replacement occurs without stronger live-device evidence than the current paper cases.

## Success Criteria

The next-stage large workload is only worth promoting if it satisfies all of the following on live device runs:

- It is centered on `Gemma1B` as the response-stage model.
- It beats the corresponding strong static baseline live on device.
- It preserves bounded quality.
- It improves either:
  - end-to-end latency over the current workload headline, or
  - the paper story by making `VTCM` / `HTP` and resident-window control materially more central.
- Any replacement candidate must be both cleaner architecturally and stronger numerically than the current paper case.

## Decision Rule

If the new large-workload lane does not clear the live-device bar above, keep the existing paper workloads and treat `Gemma270` as a bounded comparison lane only.
