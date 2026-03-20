# Hardware Optimization Sweep Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a measured live-device CPU thread sweep and a provenance-tagged hardware profile sweep to the current KnobPilot repo.

**Architecture:** Reuse the existing device workload helpers and report-writing style. Add one measured script for `gemma270.cpu` thread counts and one modeled hardware-profile sweep layer that composes on top of the current exhaustive workload manifests.

**Tech Stack:** Python, existing KnobPilot simulator/reporting modules, adb, LiteRT-LM device binary.

---

### Task 1: Add failing tests for the live CPU thread sweep

**Files:**
- Create: `tests/test_live_device_cpu_thread_sweep.py`
- Create: `scripts/tests/test_run_live_device_cpu_thread_sweep.py`

**Step 1: Write the failing tests**

- Add a unit test for summary generation that verifies:
  - baseline thread count is preserved
  - best thread count is identified by latency
  - speedup versus baseline is computed
- Add a unit test for report writing that verifies JSON, Markdown, and HTML outputs.
- Add a CLI test that invokes the new script in a dry-run/fake-run mode.

**Step 2: Run tests to verify they fail**

Run:

```bash
python3 -m unittest tests.test_live_device_cpu_thread_sweep -v
python3 -m unittest scripts.tests.test_run_live_device_cpu_thread_sweep -v
```

Expected: missing module or missing script failure.

### Task 2: Implement the live CPU thread sweep

**Files:**
- Create: `eval/live_device_cpu_thread_sweep.py`
- Create: `scripts/run_live_device_cpu_thread_sweep.py`
- Modify: `executor/device_workloads.py`

**Step 1: Add minimal implementation**

- Extend `_run_gemma270_cpu` to accept an optional `num_cpu_threads`.
- Add a helper that runs the thread sweep for a bounded set such as `1,2,4,8`.
- Add summary/report writers matching the repo’s JSON/Markdown/HTML pattern.
- Add a CLI entrypoint that:
  - checks adb
  - runs the sweep
  - writes artifacts

**Step 2: Run tests**

Run:

```bash
python3 -m unittest tests.test_live_device_cpu_thread_sweep -v
python3 -m unittest scripts.tests.test_run_live_device_cpu_thread_sweep -v
```

Expected: PASS.

### Task 3: Add failing tests for hardware profile sweep

**Files:**
- Create: `tests/test_hardware_profile_sweep.py`
- Create: `scripts/tests/test_run_knobpilot_hardware_profile_sweep.py`

**Step 1: Write the failing tests**

- Verify profile application preserves provenance fields.
- Verify summary identifies best profile per workload/scenario.
- Verify report writing emits JSON/Markdown/HTML.
- Verify CLI emits expected artifact files.

**Step 2: Run tests to verify they fail**

Run:

```bash
python3 -m unittest tests.test_hardware_profile_sweep -v
python3 -m unittest scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
```

Expected: missing module or missing script failure.

### Task 4: Implement the hardware profile sweep

**Files:**
- Create: `eval/hardware_profile_sweep.py`
- Create: `scripts/run_knobpilot_hardware_profile_sweep.py`
- Modify: `eval/knob_sweep.py` only if shared helpers are needed

**Step 1: Add minimal implementation**

- Define explicit hardware profiles and provenance:
  - measured CPU thread profiles
  - doc-modeled cache/zero-copy/HTP profiles
- Apply them on top of feasible manifests from the current sweep/catalog.
- Emit structured rows and summary artifacts.

**Step 2: Run tests**

Run:

```bash
python3 -m unittest tests.test_hardware_profile_sweep -v
python3 -m unittest scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
```

Expected: PASS.

### Task 5: Run measured and modeled experiments

**Files:**
- Output: `docs/reports/gemma270_cpu_thread_sweep_20260316/`
- Output: `docs/reports/knobpilot_hardware_profile_sweep_20260316/`

**Step 1: Run measured CPU thread sweep**

Run:

```bash
python3 scripts/run_live_device_cpu_thread_sweep.py \
  --output-dir docs/reports/gemma270_cpu_thread_sweep_20260316
```

**Step 2: Run modeled hardware profile sweep**

Run:

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_20260316
```

### Task 6: Update repo docs and verify everything

**Files:**
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`

**Step 1: Link the new artifacts and summarize the measured/modelled findings**

**Step 2: Run full verification**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: PASS.
