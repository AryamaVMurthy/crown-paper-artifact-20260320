# Repeated Backend-State Closure

Date: `2026-03-18`

## Goal

Promote only repeated-run backend/state conclusions into the paper-supporting evidence base and close the retained state matrix with explicit repeated evidence.

## Primary artifact

- [report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/repeated_backend_state_20260318/report.md)

## Retained conclusions

- `vlm_one_shot` repeated direct `warm_cache` still favors `cpu` over the retained NPU alternative.
- `vlm_one_shot` repeated direct `true_reset` favors `npu_only`.
- `voice_assistant` repeated direct `warm_cache` keeps `heterogeneous_cpu_npu` as the winner.
- the retained reset-heavy live voice stream also keeps `heterogeneous_cpu_npu` under `true_reset` disturbance with zero reset-step regret.
- the retained repeated `multimodal_rag` hot stream keeps `multimodal-rag-mixed-cpu` as the warm-cache winner.
- the retained repeated `multimodal_rag` reset-heavy stream also keeps `multimodal-rag-mixed-cpu` as the true-reset winner.

## Remaining repeated-state gaps

None in the retained workload set.

## Paper impact

This closes the repeated live-state matrix for all three retained workloads.
