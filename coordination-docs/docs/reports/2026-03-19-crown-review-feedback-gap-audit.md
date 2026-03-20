# CROWN Review-Feedback Gap Audit

**Date:** 2026-03-19

## Fixed inputs now available
- Exact deployed policy objective and threshold rules:
  - `docs/reports/policy_parameterization_20260319/summary.json`
- Measured energy/power rows with explicit coverage limits:
  - `docs/reports/energy_thermal_summary_20260319/summary.json`
- Prior-work positioning basis:
  - `docs/reports/2026-03-19-crown-differentiation-table-source-log.md`

## Main paper gaps that remained before rewrite
1. The paper still used `bounded quality`, `latency-quality`, and `\hat{Q}` language in the introduction, methodology, and objective.
2. The planner objective in the paper did not match the deployed scheduler objective.
3. The paper described resident-window behavior conceptually, but not with the exact thresholds and rules used in code.
4. The paper had no explicit energy/power subsection even though retained battery-backed rows exist.
5. The paper had no compact differentiation table against the closest systems.

## Evidence-backed replacements
### Replace symbolic objective
- from:
  - `\hat{L} + \lambda_M \hat{M} + \lambda_X \hat{X} + \lambda_Q I[\hat{Q} < Q_{min}]`
- to:
  - `objective_ms = base_total_latency_ms - profile_benefit_ms - future_cache_benefit_ms + memory_pressure_cost_ms`

### Replace vague control prose
- from:
  - `bounded-quality filtering`
- to:
  - `support-safe admissibility filtering`
- and:
  - exact resident-window / preload / pressure rules

### Add exact parameterization
- calibration samples: `18`
- sparse-horizon bank: `21 -> 3`, exact winner match `1.0`
- phase-ownership bank rows: `6`
- planner overhead: sub-millisecond, measured from real candidate sets

### Add modest venue-alignment energy slice
- measurement mode:
  - `battery_current_voltage_only`
- thermal:
  - unavailable in retained reports
- paper should state this explicitly rather than implying a full thermal study

## Remaining constraints
1. Do not invent thermal-zone data.
2. Do not claim universal energy coverage.
3. Do not promote accuracy as a scheduler optimization axis.
4. Keep the paper under 12 pages after integration.
