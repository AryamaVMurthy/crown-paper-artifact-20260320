# Qualcomm HTP and VTCM Combo Sweep Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Measure the combined `HTP performance mode × VTCM size` surface on the verified `gemma270.npu` lane and publish a bounded artifact showing whether the two measured gains stack.

**Architecture:** Reuse the existing env-driven Qualcomm option support and the verified Gemma270 NPU device helper. Add one live-device sweep script that iterates the bounded cross product, emits structured reports, and fails fast on any invalid exact-output run.

**Tech Stack:** Python, LiteRT-LM Android runner, adb, existing report-writing helpers.

---

### Task 1: Add failing CLI/report test

**Files:**
- Create: `scripts/tests/test_run_live_device_gemma270_npu_combo_sweep.py`

**Step 1: Write the failing test**

- Verify the CLI emits `report.json`
- Verify the summary selects the best `(mode, vtcm)` combination by latency

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma270_npu_combo_sweep -v
```

Expected: FAIL because the script does not exist yet.

### Task 2: Implement the combo sweep

**Files:**
- Create: `scripts/run_live_device_gemma270_npu_combo_sweep.py`

**Step 1: Write minimal implementation**

- Sweep the bounded cross product:
  - modes: `default,sustained_high_performance,burst,high_performance,balanced`
  - VTCM sizes: `0,2,4,8`
- Reuse `_run_gemma270_npu`
- Emit JSON, Markdown, and HTML reports

**Step 2: Run test to verify it passes**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma270_npu_combo_sweep -v
```

Expected: PASS.

### Task 3: Run measured combo sweep and verify

**Files:**
- Output: `docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/`

**Step 1: Run the combo sweep**

Run:

```bash
python3 scripts/run_live_device_gemma270_npu_combo_sweep.py \
  --output-dir docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316
```

**Step 2: Verify**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma270_npu_combo_sweep -v
```

Expected: PASS.
