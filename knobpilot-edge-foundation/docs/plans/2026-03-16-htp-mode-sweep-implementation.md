# HTP Mode Sweep Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Expose Qualcomm HTP performance mode as an explicit LiteRT-LM runtime control and measure it on the safe Gemma270 NPU lane.

**Architecture:** Add validated environment parsing in the shared Qualcomm NPU option helper so all existing LiteRT-LM NPU executors inherit the same behavior. Then rebuild only the Android `litert_lm_advanced_main` binary and run a bounded device sweep.

**Tech Stack:** C++, Bazel, adb, LiteRT-LM Android binary, Python reporting helpers.

---

### Task 1: Add failing C++ tests for HTP mode selection

**Files:**
- Modify: `third_party/litert-lm/runtime/executor/qualcomm_npu_options_test.cc`

**Step 1: Write failing tests**

- Verify default behavior remains `Burst` when the env var is unset.
- Verify `balanced` is accepted and mapped correctly.
- Verify an invalid value returns an error instead of silently falling back.

**Step 2: Run test to verify it fails**

Run:

```bash
cd third_party/litert-lm
bazel test //runtime/executor:qualcomm_npu_options_test
```

Expected: FAIL because the new env-controlled behavior does not exist yet.

### Task 2: Implement HTP mode parsing and configuration

**Files:**
- Modify: `third_party/litert-lm/runtime/executor/qualcomm_npu_options.cc`

**Step 1: Write minimal implementation**

- Add parsing for `LITERT_LM_QNN_HTP_PERFORMANCE_MODE`.
- Map accepted strings to Qualcomm HTP enums.
- Return explicit errors on invalid values.

**Step 2: Re-run targeted test**

Run:

```bash
cd third_party/litert-lm
bazel test //runtime/executor:qualcomm_npu_options_test
```

Expected: PASS.

### Task 3: Add measured sweep helper

**Files:**
- Create: `scripts/run_live_device_gemma270_npu_htp_sweep.py`
- Create: `scripts/tests/test_run_live_device_gemma270_npu_htp_sweep.py`

**Step 1: Write the failing CLI test**

- Verify the script writes JSON/Markdown/HTML outputs from mocked rows.

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma270_npu_htp_sweep -v
```

Expected: FAIL because the script does not exist yet.

**Step 3: Implement the helper**

- Build/push the Android binary separately as a prerequisite.
- Run `gemma270.npu` for `burst`, `balanced`, and `sustained_high_performance`.
- Fail fast on invalid output.

### Task 4: Build, deploy, and run the bounded sweep

**Files:**
- Output: `docs/reports/gemma270_npu_htp_sweep_20260316/`

**Step 1: Build Android binary**

Use a bounded build for:

```bash
cd third_party/litert-lm
ANDROID_NDK_HOME=... ANDROID_NDK_ROOT=... bazel build --config=android_arm64 \
  //runtime/engine:litert_lm_advanced_main \
  --override_repository=litert=../litert \
  --jobs=4 \
  --local_resources=cpu=4 \
  --local_resources=memory=8192 \
  --loading_phase_threads=2
```

**Step 2: Push rebuilt binary to the existing Gemma matrix device path**

**Step 3: Run the measured sweep**

```bash
python3 scripts/run_live_device_gemma270_npu_htp_sweep.py \
  --output-dir docs/reports/gemma270_npu_htp_sweep_20260316
```

### Task 5: Update docs and verify

**Files:**
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`

**Step 1: Link the new report and summarize the measured mode result**

**Step 2: Run repo verification**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: PASS.
