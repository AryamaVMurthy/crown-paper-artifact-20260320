# Live Device GQA Study Expansion Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a broader device-backed FastVLM GQA study to the KnobPilot live and holdout bundles, with explicit measured accuracy gates and no hidden fallback behavior.

**Architecture:** Reuse the verified `_run_fastvlm_npu()` path in `executor/device_workloads.py` for every sample, but replace the current tiny hand-matched slice as the only grounded GQA evidence with a second deterministic 20-case study scored through the benchmark-side `eval_gqa.is_correct_gqa_answer()` matcher. Wire the study into live reports, holdout aggregation, end-to-end acceptance, and top-level status artifacts while keeping the existing 5-case curated slice for exact-output stability evidence.

**Tech Stack:** Python 3.12, unittest, adb-backed device execution, existing FastVLM LiteRT runtime path, benchmark-side GQA matcher from `Liquid_benchmarking_image tokens pruning`.

---

### Task 1: Add failing tests for the broader GQA study surface

**Files:**
- Modify: `tests/test_device_workloads.py`
- Modify: `tests/test_end_to_end_runner.py`

**Step 1: Write the failing tests**

Add tests for:
- live-device GQA study execution over a deterministic 20-case sample set
- live-device report aggregation for the broader GQA study in repeated holdout mode
- end-to-end acceptance checks for study coverage and minimum measured accuracy
- top-level `status.json` / `status.md` fields for the new study counts

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest \
  tests.test_device_workloads.DeviceWorkloadsTest.test_run_live_device_gqa_study_uses_benchmark_matcher \
  tests.test_device_workloads.DeviceWorkloadsTest.test_end_to_end_acceptance_includes_live_device_gqa_study_checks_when_present \
  tests.test_device_workloads.DeviceWorkloadsTest.test_end_to_end_acceptance_includes_live_device_holdout_gqa_study_checks_when_present \
  tests.test_end_to_end_runner.EndToEndRunnerTest.test_end_to_end_runner_emits_complete_bundle_tree \
  -v
```

Expected: FAIL because the broader GQA study functions, acceptance hooks, and status fields do not exist yet.

**Step 3: Write minimal implementation**

No implementation in this task.

**Step 4: Run test to verify it still fails for the expected reason**

Run the same command again and confirm the missing-study behavior is the failure.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 2: Implement the deterministic 20-case live-device GQA study

**Files:**
- Modify: `executor/device_workloads.py`
- Test: `tests/test_device_workloads.py`

**Step 1: Write the failing test**

Use the tests from Task 1 as the red state.

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest \
  tests.test_device_workloads.DeviceWorkloadsTest.test_run_live_device_gqa_study_uses_benchmark_matcher \
  -v
```

Expected: FAIL because the live-device GQA study path does not exist.

**Step 3: Write minimal implementation**

Implement:
- explicit deterministic 20-case sample-id tuple for the broader study
- sample loader for the 20-case study
- benchmark-side matcher loader using `eval_gqa.is_correct_gqa_answer`
- `_run_live_device_gqa_study(...)` that:
  - runs the verified FastVLM NPU path for every sample
  - scores each prediction with the benchmark matcher
  - records per-case latency and correctness
  - emits explicit summary metrics including `sample_count`, `correct`, `accuracy`, and `minimum_accuracy`
- integrate the study into:
  - `run_live_device_workloads(...)`
  - `aggregate_live_device_reports(...)`
  - `_write_live_device_report(...)`
  - `_write_live_device_holdout_report(...)`

Use the measured baseline from the current real-device probe:
- deterministic 20-case slice accuracy: `0.60`
- acceptance floor for the study: `>= 0.55`

No fallback behavior:
- if the benchmark matcher path is unavailable, raise a hard error
- if any sample image is missing, raise a hard error

**Step 4: Run test to verify it passes**

Run the same command and confirm it passes.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 3: Extend acceptance and top-level status for the broader study

**Files:**
- Modify: `eval/acceptance.py`
- Modify: `scripts/run_knobpilot_end_to_end.py`
- Modify: `tests/test_device_workloads.py`
- Modify: `tests/test_end_to_end_runner.py`

**Step 1: Write the failing test**

Use the acceptance and status tests from Task 1 as the red state.

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest \
  tests.test_device_workloads.DeviceWorkloadsTest.test_end_to_end_acceptance_includes_live_device_gqa_study_checks_when_present \
  tests.test_device_workloads.DeviceWorkloadsTest.test_end_to_end_acceptance_includes_live_device_holdout_gqa_study_checks_when_present \
  tests.test_end_to_end_runner.EndToEndRunnerTest.test_end_to_end_runner_emits_complete_bundle_tree \
  -v
```

Expected: FAIL because the broader-study acceptance and status fields are not emitted yet.

**Step 3: Write minimal implementation**

Implement:
- live acceptance checks for:
  - broader-study coverage
  - broader-study minimum accuracy
- holdout acceptance checks for:
  - broader-study per-run minimum accuracy
  - broader-study repeated stability
- status fields for:
  - `live_device_gqa_study_case_count`
  - `live_device_holdout_gqa_study_case_count`

**Step 4: Run test to verify it passes**

Run the same command and confirm it passes.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 4: Refresh docs and generate fresh device-backed evidence

**Files:**
- Modify: `README.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Generate: `docs/reports/knobpilot_end_to_end_live_20260316/`
- Generate: `docs/reports/knobpilot_end_to_end_live_holdout_20260316/`

**Step 1: Run local verification**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: all tests pass.

**Step 2: Run the single live-device bundle**

Run:

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir docs/reports/knobpilot_end_to_end_live_20260316 \
  --run-live-device
```

Expected:
- live acceptance passes
- 9-case quality suite still passes
- 5-case curated slice still passes
- 20-case broader GQA study reaches at least `0.55` accuracy

**Step 3: Run the repeated live holdout**

Run:

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir docs/reports/knobpilot_end_to_end_live_holdout_20260316 \
  --run-live-device-holdout \
  --live-repeat-count 2 \
  --live-cooldown-seconds 5
```

Expected:
- holdout acceptance passes
- both runs satisfy the broader-study minimum accuracy
- repeated workload, stage-probe, curated-slice, and broader-study outputs remain stable

**Step 4: Review generated artifacts**

Check:
- `docs/reports/knobpilot_end_to_end_live_20260316/status.json`
- `docs/reports/knobpilot_end_to_end_live_20260316/acceptance_report.md`
- `docs/reports/knobpilot_end_to_end_live_20260316/live_device/report.json`
- `docs/reports/knobpilot_end_to_end_live_holdout_20260316/status.json`
- `docs/reports/knobpilot_end_to_end_live_holdout_20260316/acceptance_report.md`
- `docs/reports/knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.json`

**Step 5: Commit**

Skip commit during active implementation batch.
