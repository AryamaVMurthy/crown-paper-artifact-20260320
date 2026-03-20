# Simulator Error Decomposition

Date: `2026-03-18`

## Goal

Explain why the simulator is still useful for ranking even though scalar stage-composed latency error remains too high for exact end-to-end substitution.

## Primary artifact

- [report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/simulator_error_decomposition_20260318/report.md)

## Retained conclusions

- FastVLM variant ranking is still the strongest simulator result:
  - best-match rate `1.0`
  - top-3 recall `1.0`
  - variant latency MAPE `17.45%`
- Across the configured robustness scenarios, simulator winners remain stable for all `3/3` retained workloads.
- Workload-comparison direction is preserved for all `3/3` retained workload deltas.
- Scalar stage error is concentrated in:
  - FastVLM live-workload proxy stages
  - retrieval-stage modeling

## Why it helps the paper

This lets the paper explain the simulator boundary more precisely:

- ranking and directional comparisons are trustworthy on the retained artifact surface,
- exact scalar latency is still not,
- and the largest remaining error comes from a small set of stage/source families rather than from uniform model weakness.
