# Live Scheduler vs Static Baselines Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a real live-device scheduler-vs-static baseline evaluation path that executes manifest-selected stages on device, logs candidate filtering and predictions, and reports measured regret/ranking evidence.

**Architecture:** Keep the current measured bundle and scheduler intact, but add a new live evaluation runner that reuses the existing manifest catalog, simulator, and device stage executors. The main change is to make live workload execution manifest-aware instead of hard-coded to retained winning lanes, then layer baseline comparison and reporting on top of that.

**Tech Stack:** Python 3, LiteRT/LiteRT-LM/Whisper Android runners via `adb`, existing manifest/scheduler/simulator modules, unittest.

---

### Task 1: Lock the live-evaluation scope and failure conditions

**Files:**
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`
- Test: `tests/test_end_to_end_runner.py`

**Step 1: Write the failing test**

Add a test that expects the end-to-end runner to expose a dedicated scheduler-baseline evaluation status block instead of silently reusing the old selected-manifest-only path.

**Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_end_to_end_runner -v`
Expected: FAIL because the status/report does not yet include scheduler-baseline evaluation metadata.

**Step 3: Write minimal implementation**

Add a new status section and report references for the new evaluation slice.

**Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_end_to_end_runner -v`
Expected: PASS

### Task 2: Make live workload execution manifest-aware

**Files:**
- Modify: `executor/device_workloads.py`
- Test: `tests/test_device_workloads.py`

**Step 1: Write the failing test**

Add tests that construct different manifests for the same workload and assert that:
- the selected stage ids actually drive execution
- CPU vs NPU stage choices are reflected in the executed stages and outputs
- unsupported stage combinations raise explicit errors instead of being silently coerced

**Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_device_workloads -v`
Expected: FAIL because workload execution currently hard-codes `fastvlm.npu` and `gemma270.npu` in multiple workload paths.

**Step 3: Write minimal implementation**

Refactor `executor/device_workloads.py` so workloads are executed through stage-id dispatch helpers that honor the manifest stages for:
- `vlm_one_shot`
- `voice_assistant`
- `multimodal_rag`

Add explicit validation for stage order/family requirements per workload.

**Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_device_workloads -v`
Expected: PASS

### Task 3: Add device-backed scheduler-vs-static baseline evaluation

**Files:**
- Create: `eval/live_scheduler_baselines.py`
- Modify: `scripts/run_knobpilot_end_to_end.py`
- Test: `tests/test_end_to_end_runner.py`

**Step 1: Write the failing test**

Add a test that expects the runner to emit:
- scheduler choice
- static baseline results
- predicted vs measured latency
- regret vs measured best feasible plan
- filtered candidate information

**Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_end_to_end_runner -v`
Expected: FAIL because no such evaluation/report exists yet.

**Step 3: Write minimal implementation**

Implement a small evaluation module that:
- builds candidate manifests per workload
- runs the scheduler on the current runtime state
- executes the selected manifest and named static baselines on device
- computes measured best-feasible plan, regret, and prediction error
- writes JSON/Markdown/HTML summary artifacts

**Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_end_to_end_runner -v`
Expected: PASS

### Task 4: Log support-aware filtering and cache/runtime state

**Files:**
- Modify: `scheduler/planner.py`
- Modify: `simulator/model.py`
- Modify: `eval/live_scheduler_baselines.py`
- Test: `tests/test_knobpilot_foundation.py`

**Step 1: Write the failing test**

Add a test that expects scheduler decisions to preserve:
- filtered candidate ids with reasons
- runtime state used for selection
- provenance for calibration support

**Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_knobpilot_foundation -v`
Expected: FAIL because the current decision only returns the ranking and optional fallback reason.

**Step 3: Write minimal implementation**

Extend decision/report structures to include explicit filtering/provenance fields required for the paper.

**Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests.test_knobpilot_foundation -v`
Expected: PASS

### Task 5: Execute the device-backed evaluation slice and regenerate docs

**Files:**
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`

**Step 1: Run verification tests**

Run:
- `python3 -m unittest discover -s tests -v`
- `python3 -m unittest discover -s scripts/tests -v`

Expected: all pass

**Step 2: Run the live evaluation**

Run the new live scheduler-vs-static evaluation command against the connected device and store artifacts under `docs/reports/`.

**Step 3: Validate outputs**

Confirm the generated report includes:
- scheduler-selected plan per workload
- measured static baselines
- measured best-feasible plan
- regret
- prediction error
- support-aware filtering reasons
- runtime/cache-state metadata

**Step 4: Refresh repo docs**

Update the README, runbook, and foundation status to reference the new artifact and summarize the bounded claims.
