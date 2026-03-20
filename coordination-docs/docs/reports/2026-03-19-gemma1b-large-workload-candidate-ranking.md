# Gemma1B Large Workload Candidate Ranking

**Date:** March 19, 2026

## Goal

Rank the existing large `Gemma1B` response-stage workloads that are already supported in code or measured artifacts, and identify which ones are worth promoting into the next live scheduler stage.

## Candidate Set

Only two backed large `Gemma1B` response-stage workload families currently exist in the checked-in surfaces:

1. `voice_assistant`
   - representative measured manifest:
     - `voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam2.ctx1024.out128`
   - code manifests:
     - `voice-assistant-cpu-large`
     - `voice-assistant-npu-large`

2. `multimodal_rag`
   - representative measured manifest:
     - `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out128`
   - code manifest:
     - `multimodal-rag-large`

No third large `Gemma1B` multi-model family is currently backed strongly enough in the repo to promote into the next stage.

## Ranking Criteria

The ranking uses the stage-0 scope criteria plus the paper’s current direction:

- `Gemma1B` must be the response-stage model.
- Multiple models must participate end to end.
- Resident-window control must plausibly matter.
- Explicit CPU/NPU phase ownership must be meaningful.
- `HTP` / `VTCM` control on the `gemma1b.npu` response stage must have a credible role.
- The workload must be closable live without unsupported overlap or hidden fallback.
- A paper replacement is allowed only if the workload is both cleaner architecturally and stronger numerically than the current retained case.

## Ranked Candidates

### 1. `large_multimodal_rag_gemma1b`

**Manifest family**
- `fastvlm` -> `embeddinggemma` -> `gemma1b`
- currently seen in measured artifacts as `cpu -> cpu -> npu`

**Why this ranks first**
- It is the richest architectural fit for the paper:
  - visual front end
  - retrieval stage
  - large response-stage model
- It uses three stages, so resident-window lifetime, transfer/handoff cost, and stage ownership are all meaningful.
- It gives the scheduler a real reason to coordinate CPU cache state and a bounded NPU combo policy in one end-to-end plan.
- It is the best place to make `Gemma1B` central rather than incidental.

**Current blocker**
- The checked-in live scheduler exclusions say `multimodal-rag-large` is not yet bounded-quality-feasible for the retained live suite.

**Promotion condition**
- Promote this case only if the large `Gemma1B` lane clears bounded-quality live checks and beats the current retained RAG case or materially strengthens the hardware-control story with comparable live latency.

### 2. `large_voice_assistant_gemma1b`

**Manifest family**
- `whisper` -> `gemma1b`
- currently seen in measured artifacts as `cpu -> npu`

**Why this ranks second**
- It is simpler and easier to close live than the three-stage RAG path.
- It still preserves the paper’s core direction:
  - explicit phase ownership
  - `Gemma1B` as the response engine
  - bounded `HTP` / `VTCM` refinement on the NPU stage
- It is the most likely fast path for a clean first live closure.

**Why it is not first**
- It is only a two-stage path, so the resident-window and transfer story is less rich than large RAG.
- Architecturally it strengthens the paper less than a full multi-model visual-plus-retrieval-plus-response lane.

**Current blocker**
- The checked-in live scheduler exclusions say the `Gemma1B` large voice lanes are not yet bounded-quality-feasible for the retained exact-output control prompt.

**Promotion condition**
- Promote only if the large voice lane clears live quality checks and materially beats the retained voice winner or becomes a cleaner `Gemma1B`-first replacement with strong live evidence.

## Decision

Next-stage implementation should proceed in this order:

1. `large_multimodal_rag_gemma1b`
2. `large_voice_assistant_gemma1b`

The first goal is not paper replacement. The first goal is to make these exact `Gemma1B` large lanes bounded-quality-feasible and measurable in the live scheduler path. Only after that should replacement be considered.

## Evidence Sources

- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/workloads.py`
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_large_workload_inventory_20260319/report.md`
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.json`
