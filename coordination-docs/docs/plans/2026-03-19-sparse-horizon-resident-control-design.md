# Sparse Horizon Resident Control Design

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:writing-plans to create the implementation plan.

**Goal:** Strengthen the SM8750 scheduler by combining the proven sparse profile-family reduction with a workload-repeat-aware resident-window controller, then evaluate whether the combined control plane improves latency or stability on the current live stream families.

**Architecture:** Keep the current resident-window scheduler as the base control plane. Add two same-direction refinements only: (1) a sparse profile-family gate derived from the retained 3-family result, and (2) a repeat-horizon term derived from `queue_workload_ids` and future stage reuse. The scheduler should remain support-aware and lease-aware, but should stop over-trusting exact stage reuse when the future request queue does not justify it. No paper changes until a new measured result is backed by replay or live traces.

**Tradeoffs:**  
- Sparse gating is the more novel technical piece, because it compresses the profile search surface from 21 families to 3 without losing the observed winners.  
- Repeat-horizon is the more likely speedup lever, because it can prevent false cache positives on mixed streams and tighten lease renewal / eviction decisions.  
- The combined approach is more defensible than either one alone: sparse gating keeps the control surface small, and horizon lookahead keeps the control decisions honest.

**Tech Stack:** Python, unittest, existing scheduler/simulator/eval code, measured JSON/CSV artifacts, current report builders.

**Measured evidence backing this design:**
- sparse controller report preserves all 12 winners with a 7x profile-family reduction
- preload gating is already saturated, so more threshold tuning is not a meaningful next step
- resident-window lease control is already strong, but it still uses only exact stage reuse and coarse pressure terms
- mixed stream traces show that exact-stage cache awareness can regress when future workload structure is not considered

**What this design is not:**
- not a new workload story
- not a simulator-first paper
- not a paper update
- not a split-path LiteRT claim
- not a broad search over more knobs

---

## Control Concepts

### 1. Sparse profile-family gate
Use the retained sparse-controller evidence to restrict the scheduler to a small, explicit family set:
- `measured_cpu_cache_warm`
- `doc_modeled_cache_hot`
- `measured_npu_vtcm_8mb`

The gate should not invent new families. It should use the measured sparse set as a compact control vocabulary for the scheduler’s tuning and explanation path.

### 2. Repeat-horizon resident control
Extend the current lease logic so that a stage is preserved only when the future request queue supports it. The horizon should combine:
- exact stage reuse from `upcoming_stage_ids`
- workload repetition from `queue_workload_ids`
- pressure terms already tracked by the runtime snapshot

This should make the controller less eager to preserve hot state that is not actually reusable in the near future.

### 3. Combined policy
The scheduler should choose a manifest, then choose a sparse profile family, then decide resident keep/renew/evict using the repeat horizon. That is the intended same-direction upgrade.

---

## Success Criteria

Keep the new mechanism only if:
- it improves or preserves the current strong resident-window results on retained stream families
- it reduces at least one current mixed-stream regression or stability issue
- it does not worsen pass rate on the retained live holdouts
- it produces an explainable family gate / horizon report that can be used in the paper

