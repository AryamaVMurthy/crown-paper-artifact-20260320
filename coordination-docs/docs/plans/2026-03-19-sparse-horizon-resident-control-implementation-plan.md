# Sparse Horizon Resident Control Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement the sparse profile-family gate and workload-repeat horizon inside the resident-window scheduler, validate them on the existing holdout traces, and keep the paper unchanged unless the new mechanism yields a clearly backed speedup or stability improvement.

**Architecture:** Add a small scheduler-side control layer instead of another threshold sweep. The layer should read the retained sparse-controller result, compute a repeat-horizon signal from `queue_workload_ids` plus `upcoming_stage_ids`, and adjust resident/evict/preload decisions accordingly. Keep the change local to the scheduler and evaluation helpers so it is easy to test, easy to revert, and easy to explain.

**Tech Stack:** Python, unittest, existing `scheduler/`, `eval/`, `scripts/`, `docs/reports/`, and the current measured artifacts.

---

### Task 1: Write failing tests for the new control signals

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_warm_set_scheduler.py`
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_sparse_horizon_controller.py`

**Step 1: Add tests for repeat-horizon computation**
- verify that queue workload repetition increases the reuse horizon for a stage
- verify that no repetition keeps the horizon conservative
- verify that the horizon affects keep/renew/evict decisions

**Step 2: Add tests for sparse profile-family loading**
- verify that the scheduler can load the retained sparse profile ids from the checked-in report
- verify that the sparse gate refuses unknown families

**Step 3: Run the tests and confirm they fail before implementation**
- Run: `python3 -m unittest tests.test_warm_set_scheduler tests.test_sparse_horizon_controller -v`

### Task 2: Implement the sparse profile-family loader

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/profile_gate.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`

**Step 1: Add a loader for the sparse-controller report**
- load the retained sparse profile ids from `docs/reports/sparse_controller_20260318/report.json`
- fail fast if the report is missing or malformed

**Step 2: Add a small profile-gate helper**
- expose the sparse family ids to the scheduler
- keep the logic explicit and deterministic

**Step 3: Re-run the sparse-controller tests**
- Run: `python3 -m unittest tests.test_sparse_horizon_controller -v`

### Task 3: Add repeat-horizon scoring to the resident scheduler

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/resident_window_controller.py`

**Step 1: Compute a workload-repeat horizon**
- use `queue_workload_ids` and `upcoming_stage_ids`
- bias the horizon toward repeated workloads and repeated stages
- keep the formula conservative and explicitly bounded

**Step 2: Apply the horizon to resident decisions**
- improve keep/renew/evict decisions when reuse is real
- reduce resident preservation when queue evidence is weak

**Step 3: Re-run the resident scheduler tests**
- Run: `python3 -m unittest tests.test_warm_set_scheduler -v`

### Task 4: Wire the new policy into live/replay evaluation

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/live_scheduler_streams.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/replay_scheduler_streams.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_scheduler_streams.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_preload_gate_replay.py`

**Step 1: Add a policy mode for the combined sparse-horizon controller**
- surface the sparse profile ids and repeat-horizon decision in reports

**Step 2: Keep explicit traceability**
- record selected sparse family
- record repeat-horizon score
- record lease action

**Step 3: Re-run the relevant evaluation suites**
- voice repeated-holdout traces
- mixed stream pressure traces
- VLM reset/true-reset traces

### Task 5: Evaluate against baselines before any paper change

**Files:**
- Use existing report dirs under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Compare against**
- current cache-aware scheduler
- cache-oblivious stream policy
- static isolated-best

**Step 2: Keep the new mechanism only if**
- it improves a retained latency metric or stability metric
- it does not worsen pass rate
- it survives repeated-run validation

### Task 6: Document the accepted result only if it survives the comparison

**Files:**
- Add report under `/home/aryamavmurthy/work/multiagent-heterogenous/docs/reports/`
- Update the manuscript only after the new result is validated

**Step 1: Write the report**
- formula
- sparse family gate
- horizon term
- measured outcomes

**Step 2: If no new speedup exists, stop**
- do not update the paper
- keep the change as internal evidence only

