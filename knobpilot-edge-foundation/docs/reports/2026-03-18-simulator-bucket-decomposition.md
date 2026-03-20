# Simulator Bucket Decomposition

Date: `2026-03-18`

## Goal

Translate the simulator error story into scheduler-relevant buckets instead of only stage/source families.

## Primary artifact

- [report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/simulator_bucket_decomposition_20260318/report.md)

## Retained conclusions

- `support_feasibility` contributes zero residual error on the retained measured bundle because infeasible lanes are already filtered out.
- `state_proxy` is the dominant scalar error bucket:
  - mean latency APE `17.58`
  - max latency APE `20.95`
- `transfer_retrieval` is the next-largest bounded bucket:
  - mean latency APE `0.97`
- `core_stage_models` remain relatively well behaved:
  - mean latency APE `0.55`
- `pressure_sensitivity` is small at the scenario level:
  - mean queue/thermal pressure delta `1.08%`
  - retained winners stay stable for `3/3` workloads across `4` scenarios

## Paper impact

This lets the paper explain the simulator boundary in the language of the scheduler itself:

- support filtering removes one entire failure class,
- state-sensitive proxy lanes dominate the remaining scalar error,
- retrieval/transfer is the next error source,
- queue and thermal pressure perturb latency but not winner identity on the retained bundle.
