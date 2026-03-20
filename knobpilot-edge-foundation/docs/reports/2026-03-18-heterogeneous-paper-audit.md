# Heterogeneous Paper Audit

Date: `2026-03-18`

## Goal

Check whether prior experiment stages already complement the paper’s intended claim:

- heterogeneous CPU/NPU scheduling
- cache/runtime-state-aware decisions
- support-aware plan selection

and identify what needed to be added immediately to make the evidence more paper-suitable.

## What already supports the paper well

### Live scheduler baselines

These are already strong primary paper evidence:
- `voice_assistant`
- `multimodal_rag`
- `vlm_one_shot`

Why:
- live measured
- bounded candidate sets
- support-aware selection
- direct scheduler-vs-static comparison

### Cache-state surfaces

These are already strong:
- `gemma1b.cpu`
- `gemma270.cpu`
- `fastvlm.cpu`

These are useful but secondary:
- `gemma1b.npu`
- `gemma1b` VTCM

### Service-window cache result

This remains the strongest cache/state result in the repo:
- `Gemma1B CPU` cache-resident service window
- best retained preload-inclusive speedup: `16.050009x`

### Stream/holdout scheduler evidence

These remain strong scheduler evidence:
- support-oblivious failure
- cache-aware stream family wins
- repeated true-reset holdout robustness

## What was missing

The main missing paper-supporting surface was a clean heterogeneous ownership report:
- which stages run on CPU, GPU, or NPU in the retained best manifests
- which workload winners are heterogeneous versus homogeneous
- a clean filtered output with no incomplete or degenerate rows

## What was implemented in this batch

Added:
- report builder: [build_heterogeneous_stage_ownership_report.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/build_heterogeneous_stage_ownership_report.py)
- tests: [test_build_heterogeneous_stage_ownership_report.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_build_heterogeneous_stage_ownership_report.py)
- generated retained report: [report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/heterogeneous_stage_ownership_20260318/report.md)

The builder:
- consumes retained live baseline reports
- filters incomplete or degenerate rows
- classifies backend ownership patterns
- summarizes the best retained manifest per workload
- emits JSON, Markdown, and CSV

## New retained ownership findings

From the generated ownership report:

- `voice_assistant`
  - best manifest: `voice-assistant-hybrid-small`
  - backend pattern: `cpu->npu`
  - ownership class: `heterogeneous`
  - measured latency: `644.907 ms`

- `multimodal_rag`
  - best manifest: `multimodal-rag-mixed-cpu`
  - backend pattern: `npu->cpu->npu`
  - ownership class: `heterogeneous`
  - measured latency: `6506.124271 ms`

- `vlm_one_shot`
  - best manifest: `vlm-one-shot-cpu-small`
  - backend pattern: `cpu`
  - ownership class: `homogeneous`
  - measured latency: `4847.489642 ms`

This is useful for the paper because it converts existing baseline reports into a cleaner heterogeneous systems statement:
- not every workload should be forced onto NPU
- the best retained plan is workload-dependent
- heterogeneity wins in `voice_assistant` and `multimodal_rag`
- homogeneous CPU remains best for retained `vlm_one_shot`

## Verification

Executed:

```bash
python3 -m unittest scripts.tests.test_build_heterogeneous_stage_ownership_report -v
python3 scripts/build_heterogeneous_stage_ownership_report.py \
  --output-dir docs/reports/heterogeneous_stage_ownership_20260318 \
  docs/reports/live_scheduler_baselines_voice_small_20260316/report.json \
  docs/reports/live_scheduler_baselines_rag_mixed_20260316/report.json \
  docs/reports/live_scheduler_baselines_vlm_20260316/report.json
```

Result:
- tests: `2/2` passing
- generated report row count: `7`

## Immediate next gap

The next missing paper-supporting surface is not ownership classification anymore; it is decomposition:
- compute cost
- setup cost
- handoff / transfer cost
- helper CPU cost
- cache/state contribution

That should be the next implementation slice.
