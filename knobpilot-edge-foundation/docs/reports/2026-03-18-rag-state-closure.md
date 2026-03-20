# March 18, 2026 Multimodal RAG State Closure

## What changed

I ran two fresh repeated live stream families for `multimodal_rag`:

- warm/hot repeat: [live_scheduler_streams_rag_repeat_hot_20260318_rerun](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_rag_repeat_hot_20260318_rerun)
- reset-heavy: [live_scheduler_streams_rag_reset_cold_20260318](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_rag_reset_cold_20260318)

## Retained findings

The retained result is consistent across both state regimes:

- warm-cache/hot-repeat retained winner: `multimodal-rag-mixed-cpu`
- true-reset retained winner: `multimodal-rag-mixed-cpu`
- backend family: `heterogeneous_npu_cpu_npu`

Repeated warm-cache summary from the retained passing policies:

- mean repeated-step latency: `6405.6683 ms`
- spread: `40.3488 ms`

Repeated true-reset summary from the retained passing cache-aware reference:

- reset step means: `6233.5448 ms`, `6269.3866 ms`
- stable selected manifest across all repeats: `multimodal-rag-mixed-cpu`
- pass count: `3/3` for the retained reference policy

## Important boundary

The top-level holdout reports still show `status=fail` because `scheduler_support_oblivious` keeps selecting `multimodal-rag-cpu` and crashes. I did not hide that failure. The promoted closure result is restricted to the retained passing policies.

## Why it matters for the paper

This closes the final repeated live-state hole in the paper:

- `multimodal_rag warm_cache` is now directly closed by repeated hot-stream evidence
- `multimodal_rag true_reset` is now directly closed by repeated reset-heavy stream evidence
- together with the existing VLM and voice repeated-state studies, this completes the retained repeated live-state matrix used by the paper
- the repeated-state matrix is now complete for all three retained workloads
