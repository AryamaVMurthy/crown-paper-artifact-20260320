# Resident-Set Cache Scheduler Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement and evaluate a calibration-driven resident-set cache scheduler for the SM8750 multimodal pipelines.

**Architecture:** Extend the current scheduler with a curve-driven scoring model that learns cache, VTCM, and CPU-thread benefits from measured artifacts and uses a short-horizon resident-set utility to decide which stages to preserve across a stream.

**Tech Stack:** Python, unittest, existing KnobPilot scheduler/simulator/eval code, measured JSON/CSV artifacts.

---

### Task 1: Add failing scheduler unit tests

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_warm_set_scheduler.py`
- Test: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_warm_set_scheduler.py`

**Step 1: Write failing tests**
- add tests for:
  - curve-derived cache benefit beats a cold path when warm value is high
  - VTCM profile benefit is stage-specific and data-driven
  - keep/evict logic reacts to memory headroom and future reuse

**Step 2: Run tests to verify failure**
- Run: `python3 -m unittest tests.test_warm_set_scheduler -v`

### Task 2: Add calibration loaders for resident-set terms

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`
- Optional helper: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`

**Step 1: Implement data-driven loaders**
- derive stage warm benefit from simulator warm/cold samples
- derive CPU thread benefit from measured profile families
- derive NPU VTCM benefit from measured profile families

**Step 2: Re-run scheduler tests**
- Run: `python3 -m unittest tests.test_warm_set_scheduler -v`

### Task 3: Implement resident-set scoring

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`

**Step 1: Replace fixed score constants in the new scheduler path**
- add calibrated resident-set utility scoring
- preserve current scheduler as a baseline path

**Step 2: Re-run targeted tests**
- Run: `python3 -m unittest tests.test_warm_set_scheduler tests.test_knobpilot_foundation -v`

### Task 4: Wire the new scheduler into live stream evaluation

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/live_scheduler_streams.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_live_scheduler_streams.py`

**Step 1: Add a policy mode for the resident-set scheduler**
- expose decisions and resident actions in report output

**Step 2: Add tests**
- verify stream reports surface resident-set actions and selected profile signals

**Step 3: Run tests**
- Run: `python3 -m unittest tests.test_live_scheduler_streams -v`

### Task 5: Tune hyperparameters from measured curves

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`
- Optional report script under `scripts/`

**Step 1: Implement tuning loop**
- derive candidate scaling families from measured value distributions
- choose best setting on retained validation slices

**Step 2: Verify no fixed magic weights remain in the new path**

### Task 6: Run comparisons and keep only real wins

**Files:**
- Use existing eval scripts and report dirs under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Compare against**
- current scheduler baseline
- cache-oblivious
- static isolated-best

**Step 2: Accept only if**
- stream total latency improves
- pass rate is not worse
- regret does not materially regress

### Task 7: Document accepted results

**Files:**
- Add/modify report under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`
- Update paper if retained

**Step 1: Write report**
- exact formulas
- tuning method
- measured gains and boundaries

**Step 2: Update manuscript only if the result survives repeated comparison**
