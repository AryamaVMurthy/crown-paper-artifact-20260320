# Gemma1B Large Workloads Paper Fit Map

**Date:** March 19, 2026

## Goal

Map the current paper to the exact insertion and replacement points for a future `Gemma1B`-first large-workload update, without changing the paper before the required live evidence exists.

## Current Paper State

The paper is already structurally aligned with the right direction:

- resident-window execution-envelope control
- causal runtime state
- phase ownership
- sparse-horizon family pruning
- bounded NPU refinement

The current mismatch is not architecture. The mismatch is emphasis:

- `Gemma1B` already dominates the CPU residency story
- `Gemma270` still dominates the end-to-end NPU refinement story in the abstract, main NPU section, and conclusion

## Exact Replacement Points

### 1. Abstract

Current role:
- ends with a `Gemma270` combo-refinement sentence for voice and RAG

Replacement condition:
- only replace once `gemma1b_large_voice_probe` or `gemma1b_large_rag_probe` produces stronger live evidence

Intended replacement:
- swap the `Gemma270` bounded NPU refinement sentence for a `Gemma1B` large-workload closure sentence
- keep the same control-plane framing

### 2. Retained execution lanes table

Current role:
- includes `Gemma-3-270m-it` as retained assistant and RAG response lane

Replacement condition:
- only replace if the large `Gemma1B` voice or RAG lane becomes a retained live lane

Intended replacement:
- demote `Gemma270` to bounded comparison or secondary lane
- promote `Gemma1B` as the primary response-stage engine for the assistant / RAG story

### 3. Causal control axes table

Current role:
- `VTCM refinement` row cites:
  - `Gemma1B NPU 1.285x`
  - live `Gemma270` combo `6.177x`

Replacement condition:
- only replace the row’s second half if a `Gemma1B` large-workload end-to-end combo result is backed live

Intended replacement:
- keep direct `Gemma1B` VTCM as the lane-level knob result
- replace the `Gemma270` live combo clause with the new `Gemma1B` large workload clause if stronger

### 4. Main NPU refinement paragraph and combo table

Current role:
- centered on the live `Gemma270` combo sweep table

Replacement condition:
- only replace if a `Gemma1B` large workload passes bounded-quality live checks and wins cleanly

Intended replacement:
- either:
  - replace the table entirely with a `Gemma1B` large-workload NPU refinement table, or
  - keep the isolated `Gemma270` combo as a secondary appendix-level result and move the large `Gemma1B` live closure into the main body

### 5. Cache-state and knob-analysis sections

Current role:
- already strongly `Gemma1B`-first for CPU
- still references `Gemma270` in the NPU refinement explanation

Replacement condition:
- once large `Gemma1B` live closure exists

Intended replacement:
- keep the current `Gemma1B` CPU residency story unchanged
- convert the NPU discussion from:
  - `Gemma1B` direct knob + `Gemma270` pipeline refinement
  to:
  - `Gemma1B` direct knob + `Gemma1B` large-workload refinement

### 6. Detailed case studies

Current role:
- still centered on:
  - retained hybrid voice winner
  - retained mixed-CPU RAG winner

Replacement condition:
- only replace a case if the new large `Gemma1B` lane is both cleaner and stronger

Intended replacement order:
- replace RAG first if `multimodal-rag-large` closes live
- replace voice second if `voice-assistant-npu-large` or `voice-assistant-cpu-large` closes live and beats the retained winner

### 7. Conclusion

Current role:
- closes with:
  - `Gemma1B` CPU dominance
  - sparse-horizon result
  - `Gemma270` NPU combo refinement

Intended replacement:
- keep the first two unchanged
- replace the last sentence with a `Gemma1B`-first large-workload conclusion only if live evidence clears the current retained cases

## Exact Sections in `main.tex`

The current future replacement hotspots are:

- abstract paragraph near `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:53`
- retained execution lanes table near `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:256`
- causal axes table near `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:333`
- main NPU combo paragraph/table near `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:360`
- cache-state / knob analysis near `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:429`, `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:588`, and `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:650`
- conclusion near `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex:733`

## Decision

Do **not** update the paper yet.

Reason:
- the paper fit is clear
- the method and runner path are implemented
- the new large `Gemma1B` live result is still missing because the device link failed at USB enumeration

The paper should be updated only after the live runs behind:

- `--policy-family gemma1b_large_voice_probe`
- `--policy-family gemma1b_large_rag_probe`

produce stronger backed evidence than the current retained cases.
