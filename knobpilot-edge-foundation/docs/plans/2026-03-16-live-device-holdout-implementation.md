# Live Device Holdout Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a repeated live-device holdout runner that reruns the retained KnobPilot workloads and stage probes sequentially, aggregates stability metrics, and folds the result into end-to-end acceptance and status reports.

**Architecture:** Reuse the existing single-run `run_live_device_workloads()` path as the only source of truth, wrap it with a sequential holdout executor that writes per-run artifacts and one aggregated report, then extend the top-level runner and acceptance layer to expose repeated-run evidence without introducing hidden fallback behavior.

**Tech Stack:** Python 3.12, unittest, adb-backed device execution, existing KnobPilot manifest and report layers.

---

### Task 1: Add failing tests for repeated holdout aggregation

**Files:**
- Modify: `tests/test_device_workloads.py`

**Step 1: Write the failing tests**

Add tests for:
- repeated holdout aggregation over multiple raw live reports
- holdout runner sequential repetition with cooldown and artifact writes
- end-to-end acceptance checks for repeated live holdout evidence

**Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_device_workloads.DeviceWorkloadsTest.test_end_to_end_acceptance_includes_live_device_holdout_checks_when_present tests.test_device_workloads.DeviceWorkloadsTest.test_aggregate_live_device_reports_summarizes_repeated_runs tests.test_device_workloads.DeviceWorkloadsTest.test_run_live_device_holdout_runs_repeated_reports_with_cooldown -v`

Expected: import or attribute errors because the holdout functions and acceptance hooks do not exist yet.

**Step 3: Write minimal implementation**

No implementation in this task.

**Step 4: Run test to verify it still fails for the expected reason**

Run the same command and confirm the failure is still the missing-holdout behavior.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 2: Implement repeated live-device holdout execution

**Files:**
- Modify: `executor/device_workloads.py`
- Test: `tests/test_device_workloads.py`

**Step 1: Write the failing test**

Use the tests from Task 1 as the red state.

**Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_device_workloads.DeviceWorkloadsTest.test_aggregate_live_device_reports_summarizes_repeated_runs tests.test_device_workloads.DeviceWorkloadsTest.test_run_live_device_holdout_runs_repeated_reports_with_cooldown -v`

Expected: failure because repeated aggregation and report writing are not implemented yet.

**Step 3: Write minimal implementation**

Implement:
- `aggregate_live_device_reports(...)`
- `run_live_device_holdout(...)`
- `_write_live_device_holdout_report(...)`

Keep behavior strict:
- require `repeat_count >= 2`
- run sequentially
- apply explicit cooldown only between runs
- reuse the existing single-run executor
- write every per-run report plus one aggregated holdout report

**Step 4: Run test to verify it passes**

Run the same command and confirm it passes.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 3: Extend end-to-end acceptance and status reporting

**Files:**
- Modify: `eval/acceptance.py`
- Modify: `scripts/run_knobpilot_end_to_end.py`
- Modify: `tests/test_end_to_end_runner.py`
- Test: `tests/test_device_workloads.py`

**Step 1: Write the failing test**

Use the acceptance and end-to-end runner tests as the red state.

**Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_device_workloads.DeviceWorkloadsTest.test_end_to_end_acceptance_includes_live_device_holdout_checks_when_present tests.test_end_to_end_runner.EndToEndRunnerTest.test_end_to_end_runner_emits_complete_bundle_tree -v`

Expected: failure because holdout-aware acceptance checks and status fields are not emitted yet.

**Step 3: Write minimal implementation**

Implement:
- `device_holdout_report` support in `build_end_to_end_acceptance_report(...)`
- holdout checks for run budget, run pass status, workload stability, and stage-probe stability
- CLI flags in `run_knobpilot_end_to_end.py` for repeated holdout execution
- holdout fields in `status.json` and `status.md`

**Step 4: Run test to verify it passes**

Run the same command and confirm it passes.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 4: Verify locally and on the connected device

**Files:**
- Generate: `docs/reports/knobpilot_end_to_end_live_holdout_20260316/`

**Step 1: Run local verification**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: all tests pass.

**Step 2: Run repeated live holdout**

Run:

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir docs/reports/knobpilot_end_to_end_live_holdout_20260316 \
  --run-live-device-holdout \
  --live-repeat-count 2 \
  --live-cooldown-seconds 5
```

Expected: pass with aggregated holdout artifacts in `live_device_holdout/`.

**Step 3: Review generated artifacts**

Check:
- `status.json`
- `acceptance_report.md`
- `live_device_holdout/holdout_report.json`
- `live_device_holdout/holdout_report.md`

**Step 4: Commit**

Skip commit during active implementation batch.

