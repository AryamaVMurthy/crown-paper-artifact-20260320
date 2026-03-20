# Resident-Window Lease Control Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement a lease-based resident-window control plane for SM8750 that tracks warm-state age, renews or evicts state using measured reuse horizons, and evaluates the result against the retained resident-window baseline before any paper updates.

**Architecture:** Extend the existing runtime snapshot with explicit lease-age handling, then replace the current resident-window lookup with a lease-aware controller that uses measured surfaces plus runtime pressure signals. Wire the new lease state through the live stream evaluator so repeated-request and mixed-stream experiments can preserve or evict warm state based on a real control policy instead of a static policy choice.

**Tech Stack:** Python, unittest, existing KnobPilot scheduler/simulator/eval code, measured JSON/CSV artifacts, live-device experiment scripts.

---

### Task 1: Add failing tests for lease-age propagation

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_warm_set_scheduler.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_live_scheduler_streams.py`

**Step 1: Write the failing tests**
- add a runtime-state test that verifies warm state age is preserved and incremented across stream steps
- add a stream test that verifies reset clears warm-state age and hot state
- add a stream test that verifies newly preserved warm stages start at age 0 and old warm stages age forward

**Step 2: Run the tests to verify failure**
- Run: `python3 -m unittest tests.test_warm_set_scheduler tests.test_live_scheduler_streams -v`

### Task 2: Implement lease-aware runtime state tracking

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/live_scheduler_streams.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/manifests.py`

**Step 1: Implement the minimal state transition logic**
- update warm-stage state merging so retained stages keep their identity but gain explicit age tracking
- increment residency age when a stream step completes
- reset warm-stage age and hot state when a stream reset is requested

**Step 2: Re-run the targeted tests**
- Run: `python3 -m unittest tests.test_warm_set_scheduler tests.test_live_scheduler_streams -v`

### Task 3: Implement the lease-aware resident-window controller

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/resident_window_controller.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/hierarchical_cache_scheduler.py`

**Step 1: Add lease decision data**
- add explicit lease outputs:
  - lease action
  - lease margin
  - reuse-horizon estimate
  - keepalive / eviction rationale
- keep the existing `cold_then_warm` / `preloaded_warm` comparison as the leaf policy

**Step 2: Add hysteresis and runtime pressure gating**
- use queue depth, thermal headroom, memory headroom, and residency age to decide when to renew or evict
- preserve the current measured resident-window preference when the lease remains net-positive

**Step 3: Re-run the controller tests**
- Run: `python3 -m unittest tests.test_resident_window_controller tests.test_hierarchical_cache_scheduler -v`

### Task 4: Surface lease decisions in live scheduler reports

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/live_scheduler_streams.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_hierarchical_cache_scheduler.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_gemma1b_resident_window_scheduler.py`

**Step 1: Expose lease metadata**
- include the lease action and lease-age state in the step and summary reports
- keep the report schema explicit so the control plane can be audited

**Step 2: Re-run the report tests**
- Run: `python3 -m unittest scripts.tests.test_run_hierarchical_cache_scheduler scripts.tests.test_run_gemma1b_resident_window_scheduler scripts.tests.test_run_live_scheduler_streams -v`

### Task 5: Run the comparison experiments

**Files:**
- Use existing live-device runners and new lease-aware outputs under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Compare against the retained baselines**
- repeated resident-window service
- bounded mixed stream
- current resident-set scheduler

**Step 2: Accept only if**
- at least one live comparison improves latency or stability
- pass rate is not worse than the retained baseline
- the selected decision is explainable with measured surfaces and runtime state

### Task 6: Document accepted results only if they survive comparison

**Files:**
- Add a new report under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`
- Update the manuscript only if the new lease controller produces a retained live win

**Step 1: Write the report**
- include the lease policy
- include the measured deltas
- include the exact runtime-state conditions that made the lease win

**Step 2: Update the paper only after the experiment is verified**
- do not change the manuscript until the new method is tested and produces a clearly better speedup
