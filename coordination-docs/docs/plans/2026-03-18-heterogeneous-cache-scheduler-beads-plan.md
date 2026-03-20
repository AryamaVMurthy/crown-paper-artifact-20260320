# Heterogeneous Cache-Aware Scheduler Paper Beads Plan

## Status

This repo path does not currently have an initialized Beads database, and the active execution worktree also does not contain `.beads`. Because Beads requires an existing initialized database and the skill explicitly treats `bd init` as a human setup step, this document defines the exact task graph and creation commands to run once the correct Beads home is available.

## Recommended Beads home

Use the Beads database attached to the repo where the paper-execution work is actually tracked, or initialize one manually before creating these tasks.

If the intended repo is the execution worktree, first initialize `.beads` there manually, then run the commands from:

- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation`

## Graph overview

```text
paper-hetero-01  Define retained paper evidence policy
paper-hetero-02  Build heterogeneous win-region experiment matrix         depends on 01
paper-hetero-03  Run voice heterogeneous stage-ownership study            depends on 02
paper-hetero-04  Run multimodal RAG heterogeneous ownership study         depends on 02
paper-hetero-05  Implement reuse-aware resident-window scheduler          depends on 01
paper-hetero-06  Evaluate resident-window scheduler ablations             depends on 05
paper-hetero-07  Run reset and thermal robustness study                   depends on 05
paper-hetero-08  Run NPU contention and VTCM-aware study                  depends on 02
paper-hetero-09  Refresh simulator error decomposition                    depends on 03,04,08
paper-hetero-10  Regenerate retained figure/table assets                  depends on 06,07,08,09
paper-hetero-11  Rewrite manuscript around heterogeneous claim            depends on 10
paper-hetero-12  Final paper verification and layout pass                 depends on 11
```

## Issue definitions

### paper-hetero-01
**Title:** Define retained paper evidence policy

**Description:**
Write and enforce the exact inclusion/exclusion rules for paper figures and primary tables.

**Acceptance criteria:**
- policy doc exists
- primary paper data excludes incomplete, unsupported, `NaN`, null, and degenerate rows
- negative evidence policy is explicit

### paper-hetero-02
**Title:** Build heterogeneous win-region experiment matrix

**Description:**
Enumerate support-safe CPU/hybrid/NPU candidate cells across retained workloads, state regimes, reuse distance, burst length, and prompt/output buckets.

**Dependencies:**
- paper-hetero-01

**Acceptance criteria:**
- matrix doc exists
- each cell marked as measured, rerun, unsupported, or low-priority

### paper-hetero-03
**Title:** Run voice heterogeneous stage-ownership study

**Description:**
Measure support-safe voice pipeline ownership patterns and decompose stage compute, setup, handoff, helper CPU, and cache contributions.

**Dependencies:**
- paper-hetero-02

**Acceptance criteria:**
- retained report exists
- repeated stable rows identified
- paper-ready CSV emitted

### paper-hetero-04
**Title:** Run multimodal RAG heterogeneous ownership study

**Description:**
Measure support-safe RAG ownership patterns across FastVLM, retrieval, and Gemma stages with handoff-aware decomposition.

**Dependencies:**
- paper-hetero-02

**Acceptance criteria:**
- retained report exists
- repeated stable rows identified
- paper-ready CSV emitted

### paper-hetero-05
**Title:** Implement reuse-aware resident-window scheduler

**Description:**
Add a bounded resident-window scheduling policy that preserves warm Gemma CPU service only when reuse value justifies the cost.

**Dependencies:**
- paper-hetero-01

**Acceptance criteria:**
- planner logic implemented
- tests pass
- no hidden always-warm fallback

### paper-hetero-06
**Title:** Evaluate resident-window scheduler ablations

**Description:**
Compare FIFO, support-aware only, cache-aware only, always-warm, reuse-aware resident-window, and offline oracle policies.

**Dependencies:**
- paper-hetero-05

**Acceptance criteria:**
- retained comparison report exists
- includes mean, p50, p95, regret, warm-hit rate, pass rate

### paper-hetero-07
**Title:** Run reset and thermal robustness study

**Description:**
Measure repeated-run behavior across cold boot, cold cache, warm cache, true reset, and long-window drift regimes.

**Dependencies:**
- paper-hetero-05

**Acceptance criteria:**
- retained robustness report exists
- request-index latency and distribution summaries emitted

### paper-hetero-08
**Title:** Run NPU contention and VTCM-aware study

**Description:**
Measure contention-oblivious vs aware scheduling under retained NPU-eligible workload combinations and VTCM-sensitive cases.

**Dependencies:**
- paper-hetero-02

**Acceptance criteria:**
- retained contention/VTCM report exists
- only support-safe stable rows retained

### paper-hetero-09
**Title:** Refresh simulator error decomposition

**Description:**
Attribute ranking error across support mismatch, state mismatch, handoff/transfer mismatch, and contention mismatch where evidence exists.

**Dependencies:**
- paper-hetero-03
- paper-hetero-04
- paper-hetero-08

**Acceptance criteria:**
- decomposition report exists
- no invented attribution categories

### paper-hetero-10
**Title:** Regenerate retained figure and table assets

**Description:**
Refresh paper figure/table CSVs and builders so only retained supported evidence feeds the manuscript.

**Dependencies:**
- paper-hetero-06
- paper-hetero-07
- paper-hetero-08
- paper-hetero-09

**Acceptance criteria:**
- asset generator updated
- tests pass
- unsupported or degenerate rows excluded from primary outputs

### paper-hetero-11
**Title:** Rewrite manuscript around heterogeneous scheduling claim

**Description:**
Cut weak or benchmark-dump sections and rewrite the paper around heterogeneous win regions, cache/state, stage ownership, and resident-window scheduling.

**Dependencies:**
- paper-hetero-10

**Acceptance criteria:**
- manuscript rewritten
- main results reflect retained heterogeneous/cache/scheduling story

### paper-hetero-12
**Title:** Final paper verification and layout pass

**Description:**
Compile, render, inspect, and verify that the final paper contains no layout defects and no invalid evidence in primary figures/tables.

**Dependencies:**
- paper-hetero-11

**Acceptance criteria:**
- compile succeeds
- rendered pages checked
- final verification note written

## Creation commands

Run these after pointing to the correct Beads database.

```bash
bd create "Define retained paper evidence policy" \
  --type task \
  --priority 1 \
  --labels paper,heterogeneous,cache,scheduling \
  --description "Write and enforce the exact inclusion/exclusion rules for primary paper evidence." \
  --acceptance "Policy doc exists; primary paper data excludes incomplete, unsupported, NaN, null, and degenerate rows; negative evidence policy is explicit."

bd create "Build heterogeneous win-region experiment matrix" \
  --type task \
  --priority 1 \
  --labels paper,heterogeneous,npu,cpu \
  --deps paper-hetero-01 \
  --description "Enumerate support-safe CPU/hybrid/NPU candidate cells across retained workloads and state regimes." \
  --acceptance "Matrix doc exists; each cell marked as measured, rerun, unsupported, or low-priority."

bd create "Run voice heterogeneous stage-ownership study" \
  --type task \
  --priority 1 \
  --labels paper,voice,heterogeneous \
  --deps paper-hetero-02 \
  --description "Measure support-safe voice ownership patterns and decompose compute, setup, handoff, helper CPU, and cache contributions." \
  --acceptance "Retained report exists; repeated stable rows identified; paper-ready CSV emitted."

bd create "Run multimodal RAG heterogeneous ownership study" \
  --type task \
  --priority 1 \
  --labels paper,rag,heterogeneous \
  --deps paper-hetero-02 \
  --description "Measure support-safe RAG ownership patterns across FastVLM, retrieval, and Gemma stages." \
  --acceptance "Retained report exists; repeated stable rows identified; paper-ready CSV emitted."

bd create "Implement reuse-aware resident-window scheduler" \
  --type feature \
  --priority 1 \
  --labels paper,scheduler,cache,residency \
  --deps paper-hetero-01 \
  --description "Add bounded resident-window scheduling based on reuse value and explicit cost." \
  --acceptance "Planner logic implemented; tests pass; no hidden always-warm fallback."

bd create "Evaluate resident-window scheduler ablations" \
  --type task \
  --priority 1 \
  --labels paper,scheduler,ablation \
  --deps paper-hetero-05 \
  --description "Compare FIFO, support-aware only, cache-aware only, always-warm, reuse-aware resident-window, and offline oracle." \
  --acceptance "Retained comparison report exists; includes mean, p50, p95, regret, warm-hit rate, and pass rate."

bd create "Run reset and thermal robustness study" \
  --type task \
  --priority 2 \
  --labels paper,robustness,thermal,state \
  --deps paper-hetero-05 \
  --description "Measure repeated-run behavior across cold boot, cold cache, warm cache, true reset, and long-window drift." \
  --acceptance "Retained robustness report exists; request-index latency and distribution summaries emitted."

bd create "Run NPU contention and VTCM-aware study" \
  --type task \
  --priority 1 \
  --labels paper,npu,vtcm,contention \
  --deps paper-hetero-02 \
  --description "Measure contention-oblivious vs aware scheduling under retained NPU-eligible workload combinations." \
  --acceptance "Retained contention/VTCM report exists; only support-safe stable rows retained."

bd create "Refresh simulator error decomposition" \
  --type task \
  --priority 2 \
  --labels paper,simulator,analysis \
  --deps paper-hetero-03,paper-hetero-04,paper-hetero-08 \
  --description "Decompose ranking error across support, state, handoff, and contention mismatches where evidence exists." \
  --acceptance "Decomposition report exists; no invented attribution categories."

bd create "Regenerate retained figure and table assets" \
  --type task \
  --priority 1 \
  --labels paper,figures,assets \
  --deps paper-hetero-06,paper-hetero-07,paper-hetero-08,paper-hetero-09 \
  --description "Refresh paper asset builders so only retained supported evidence feeds the manuscript." \
  --acceptance "Asset generator updated; tests pass; unsupported or degenerate rows excluded."

bd create "Rewrite manuscript around heterogeneous scheduling claim" \
  --type feature \
  --priority 1 \
  --labels paper,writing,heterogeneous \
  --deps paper-hetero-10 \
  --description "Rewrite the paper around heterogeneous win regions, cache/state, stage ownership, and resident-window scheduling." \
  --acceptance "Manuscript rewritten; main results reflect the retained heterogeneous/cache/scheduling story."

bd create "Final paper verification and layout pass" \
  --type task \
  --priority 1 \
  --labels paper,verification,layout \
  --deps paper-hetero-11 \
  --description "Compile, render, inspect, and verify the final paper." \
  --acceptance "Compile succeeds; rendered pages checked; final verification note written."
```

## Session-start commands

After creation, start each session with:

```bash
bd ready
bd show <issue-id>
bd update <issue-id> --claim
```

At the end of the session:

```bash
bd sync
```
