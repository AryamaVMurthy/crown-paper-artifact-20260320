# Heterogeneous Stage Decomposition

Date: `2026-03-18`

## Goal

Convert the retained live heterogeneous candidates into a paper-suitable decomposition surface that explains:
- which backend ownership pattern wins per workload,
- how much of the retained latency is primary pipeline work versus validation overhead,
- and why the scheduler should not force NPU placement uniformly across workloads.

## Inputs

Fresh retained live reruns for:
- `vlm-one-shot-cpu-small`
- `vlm-one-shot-npu-small`
- `voice-assistant-cpu-small`
- `voice-assistant-hybrid-small`
- `multimodal-rag-mixed-gpu`
- `multimodal-rag-mixed-cpu`

Output directory:
- [heterogeneous_stage_decomposition_20260318](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/heterogeneous_stage_decomposition_20260318)

## Retained findings

Best manifest per workload:

- `vlm_one_shot`
  - best manifest: `vlm-one-shot-cpu-small`
  - backend pattern: `cpu`
  - ownership class: `homogeneous`
- `voice_assistant`
  - best manifest: `voice-assistant-hybrid-small`
  - backend pattern: `cpu->npu`
  - ownership class: `heterogeneous`
- `multimodal_rag`
  - best manifest: `multimodal-rag-mixed-cpu`
  - backend pattern: `npu->cpu->npu`
  - ownership class: `heterogeneous`

Primary decomposition rows from the retained run:

- `vlm-one-shot-cpu-small`
  - primary latency: `4958.311 ms`
  - validation latency: `104.155 ms`
  - validation share: `2.06%`
  - predicted transfer: `26.0 MB`
- `vlm-one-shot-npu-small`
  - primary latency: `5817.784 ms`
  - validation latency: `99.543 ms`
  - validation share: `1.68%`
  - predicted transfer: `26.0 MB`
- `voice-assistant-cpu-small`
  - primary latency: `1487.272 ms`
  - validation latency: `754.139 ms`
  - validation share: `33.65%`
  - predicted transfer: `4.0 MB`
- `voice-assistant-hybrid-small`
  - primary latency: `660.424 ms`
  - validation latency: `49.419 ms`
  - validation share: `6.96%`
  - predicted transfer: `4.0 MB`
- `multimodal-rag-mixed-gpu`
  - primary latency: `8226.393 ms`
  - validation latency: `106.106 ms`
  - validation share: `1.27%`
  - predicted transfer: `38.5 MB`
- `multimodal-rag-mixed-cpu`
  - primary latency: `6423.994 ms`
  - validation latency: `102.316 ms`
  - validation share: `1.57%`
  - predicted transfer: `38.5 MB`

## Paper-facing interpretation

This surface strengthens the paper in three ways:

1. It shows that heterogeneity is workload-dependent, not universal.
   - `voice_assistant` and `multimodal_rag` retain heterogeneous winners.
   - `vlm_one_shot` retains a homogeneous CPU winner.

2. It shows that the best heterogeneous path is not just lower total latency; it also shifts the composition of cost.
   - `voice-assistant-hybrid-small` cuts both primary latency and validation-overhead share relative to `voice-assistant-cpu-small`.

3. It provides a cleaner bridge from measured scheduler outcomes to a hardware-aware narrative.
   - `multimodal_rag` prefers `npu->cpu->npu` over `npu->gpu->npu` in the retained live suite even with the same transfer estimate, which supports a handoff/setup interpretation rather than a simplistic “more accelerator use is always better” claim.

## Verification

Executed:

```bash
python3 -m unittest scripts.tests.test_run_live_device_heterogeneous_stage_decomposition -v
python3 scripts/run_live_device_heterogeneous_stage_decomposition.py \
  --output-dir docs/reports/heterogeneous_stage_decomposition_20260318
```

Result:
- unit test passed
- live retained report regenerated

## Next use

This report should feed directly into:
- paper figure/table asset generation,
- a heterogeneous ownership/decomposition subsection,
- and the backend win-region synthesis work.
