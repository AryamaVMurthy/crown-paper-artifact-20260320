# CROWN Differentiation Table Source Log

**Date:** 2026-03-19

This log records the conservative basis used for the paper's prior-work differentiation table.

## Rows
### DistServe
- Source basis:
  - OSDI 2024 title and abstract
  - `DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving`
- Safe paper-facing interpretation:
  - phase-separated LLM serving: `Yes`
  - app-level multimodal pipelines: `Not a focus`
  - explicit runtime state on a phone-class SoC: `Not a focus`
  - cache / resident-window control: `Not a focus`

### llm.npu
- Source basis:
  - ASPLOS 2025 abstract and existing related-work framing
  - `Fast on-device LLM inference with NPUs`
- Safe paper-facing interpretation:
  - on-device LLM engine: `Yes`
  - heterogeneous ownership: `Partial`
  - app-level multimodal pipelines: `Not a focus`
  - cache / resident-window control: `Not a focus`

### HeteroInfer / HeteroLLM
- Source basis:
  - paper abstract describing heterogeneous accelerator mapping on mobile SoCs
- Safe paper-facing interpretation:
  - mobile SoC heterogeneity: `Yes`
  - phase ownership / mapping: `Yes`
  - app-level multimodal pipelines: `Not a focus`
  - cache / resident-window control: `Not a focus`

### Twill
- Source basis:
  - abstract describing scheduling of compound AI systems on heterogeneous mobile edge platforms
- Safe paper-facing interpretation:
  - app-level compound / multi-model pipelines: `Yes`
  - explicit runtime state: `Partial`
  - single-phone cache / resident-window control: `Not a focus`

### HaX-CoNN
- Source basis:
  - PPoPP 2024 abstract describing shared-memory contention-aware concurrent DNN execution on heterogeneous SoCs
- Safe paper-facing interpretation:
  - shared-memory heterogeneous SoC scheduling: `Yes`
  - concurrent DNN execution: `Yes`
  - app-level multimodal pipelines: `Not a focus`
  - resident-window control: `Not a focus`

## CROWN row
- app-level multimodal pipelines: `Yes`
- explicit runtime state: `Yes`
- cache / resident-window control: `Yes`
- phase ownership: `Yes`
- compact family pruning: `Yes`
- live phone-class closure: `Yes`

## Label policy
The paper table should only use:
- `Yes`
- `Partial`
- `Not a focus`

Binary `No` is avoided unless the cited work explicitly excludes the feature.
