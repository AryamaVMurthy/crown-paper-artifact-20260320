# Live Scheduler Streams Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a bounded mixed-stream live-device experiment that compares support-aware/cache-aware scheduling against fixed and degraded baselines on the real SM8750 pipeline.

**Architecture:** Reuse the existing manifest-faithful `run_manifest_pipeline(...)` path and `SupportAwareScheduler`, then add a stream evaluator that carries runtime state across requests, records selected plans and measured results step-by-step, and writes paper-facing reports. Keep the device execution strictly sequential and fail fast on policy-step failures.

**Tech Stack:** Python, existing KnobPilot executor/scheduler/simulator modules, unittest, JSON/Markdown report generation.

---

### Task 1: Add the failing stream-evaluator tests

**Files:**
- Create: `tests/test_live_scheduler_streams.py`

**Steps:**
1. Write a failing test for cache-aware hot-stage progression causing a later request to select a different manifest than the cache-oblivious policy.
2. Run the new test and confirm it fails because the stream evaluator does not exist yet.
3. Write a failing test for explicit policy failure when a support-oblivious scheduler picks a failing manifest.
4. Run the new test and confirm it fails for the expected missing-symbol behavior.
5. Write a failing test for per-step oracle/regret reporting in the stream report.

### Task 2: Implement the stream evaluator module

**Files:**
- Create: `eval/live_scheduler_streams.py`

**Steps:**
1. Add small dataclasses for `StreamRequest` and `StreamPolicy`.
2. Implement sequential stream execution over policies and requests using `run_manifest_pipeline(...)`.
3. Carry and log `RuntimeStateSnapshot` with explicit `hot_stage_ids`.
4. Record per-step chosen manifest, predicted latency, measured latency, step status, and hot-state transitions.
5. Add optional per-step oracle measurement over the bounded candidate set and compute regret.
6. Write `report.json` and `report.md` in the existing repo style.

### Task 3: Add a runnable paper-facing CLI

**Files:**
- Create: `scripts/run_live_scheduler_streams.py`

**Steps:**
1. Build the default mixed stream and baseline policy set.
2. Use bounded-quality candidates for the support-aware policies.
3. Add one explicit support-oblivious policy using the broader candidate set so failures remain visible.
4. Run the evaluator and emit the canonical report bundle.

### Task 4: Verify and document

**Files:**
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`

**Steps:**
1. Run targeted unit tests for the new evaluator and script.
2. Run the bounded live-device stream experiment sequentially on the connected device.
3. Update the paper-facing docs only with the measured report outputs.
4. Clean transient Python cache artifacts before closing the slice.
