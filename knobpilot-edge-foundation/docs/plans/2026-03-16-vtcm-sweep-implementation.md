# Qualcomm VTCM Sweep Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a measured SM8750 Gemma270 NPU VTCM-size sweep and integrate the resulting speedups into the existing hardware-profile sweep.

**Architecture:** Reuse the existing Qualcomm env-driven option helper, the verified Gemma270 NPU live-device helper, and the streaming hardware-profile sweep. The new slice stays explicit: VTCM is configured only through a visible env var, invalid values error out, and measured VTCM profiles remain distinct from HTP and CPU-thread profiles.

**Tech Stack:** C++, Python, LiteRT-LM Android runner, adb, existing KnobPilot report infrastructure.

---

### Task 1: Add failing tests for Qualcomm VTCM env parsing

**Files:**
- Modify: `third_party/litert-lm/runtime/executor/qualcomm_npu_options_test.cc`

**Step 1: Write the failing tests**

- Add coverage for:
  - default VTCM size remains `0`
  - `LITERT_LM_QNN_VTCM_SIZE_MB=4` applies `4`
  - invalid non-numeric values fail explicitly

**Step 2: Run test to verify it fails**

Run:

```bash
bazel test //runtime/executor:qualcomm_npu_options_test
```

Expected: FAIL because the VTCM env path does not exist yet.

### Task 2: Implement Qualcomm VTCM env support

**Files:**
- Modify: `third_party/litert-lm/runtime/executor/qualcomm_npu_options.cc`

**Step 1: Write minimal implementation**

- Add `LITERT_LM_QNN_VTCM_SIZE_MB`
- Parse an unsigned integer with explicit validation
- Apply it to Qualcomm NPU options
- Preserve fail-fast behavior for invalid values

**Step 2: Run test to verify it passes**

Run:

```bash
bazel test //runtime/executor:qualcomm_npu_options_test
```

Expected: PASS.

### Task 3: Add failing tests for a live-device VTCM sweep

**Files:**
- Create: `scripts/tests/test_run_live_device_gemma270_npu_vtcm_sweep.py`
- Modify: `tests/test_device_workloads.py`

**Step 1: Write the failing tests**

- CLI test verifies JSON artifacts and best VTCM selection
- Device workload test verifies env injection of `LITERT_LM_QNN_VTCM_SIZE_MB`

**Step 2: Run tests to verify they fail**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma270_npu_vtcm_sweep -v
python3 -m unittest tests.test_device_workloads.DeviceWorkloadsTest -v
```

Expected: FAIL because the script and env path do not exist yet.

### Task 4: Implement the live-device VTCM sweep

**Files:**
- Create: `scripts/run_live_device_gemma270_npu_vtcm_sweep.py`
- Modify: `executor/device_workloads.py`

**Step 1: Write minimal implementation**

- Reuse `_run_gemma270_npu`
- Sweep bounded VTCM sizes such as `0,2,4,8`
- Emit JSON, Markdown, and HTML reports

**Step 2: Run tests**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma270_npu_vtcm_sweep -v
python3 -m unittest tests.test_device_workloads.DeviceWorkloadsTest -v
```

Expected: PASS.

### Task 5: Add failing tests for measured VTCM profile integration

**Files:**
- Modify: `tests/test_hardware_profile_sweep.py`
- Modify: `scripts/tests/test_run_knobpilot_hardware_profile_sweep.py`

**Step 1: Write the failing tests**

- Verify measured VTCM profiles are created with measured provenance
- Verify the hardware-profile CLI loads VTCM speedups from a report

**Step 2: Run tests to verify they fail**

Run:

```bash
python3 -m unittest tests.test_hardware_profile_sweep -v
python3 -m unittest scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
```

Expected: FAIL because VTCM profile inputs are not wired yet.

### Task 6: Implement measured VTCM profile integration

**Files:**
- Modify: `eval/hardware_profile_sweep.py`
- Modify: `scripts/run_knobpilot_hardware_profile_sweep.py`

**Step 1: Write minimal implementation**

- Load VTCM report speedups
- Add `measured_npu_vtcm_*` profiles
- Keep the streaming hardware-profile path

**Step 2: Run tests**

Run:

```bash
python3 -m unittest tests.test_hardware_profile_sweep -v
python3 -m unittest scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
```

Expected: PASS.

### Task 7: Rebuild, measure, integrate, and verify

**Files:**
- Output: `docs/reports/gemma270_npu_vtcm_sweep_20260316/`
- Output: `docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316/`
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`
- Modify: `docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`

**Step 1: Rebuild Android runner**

Run:

```bash
ANDROID_NDK_HOME=/home/aryamavmurthy/android-sdk/ndk/28.1.13356709 \
ANDROID_NDK_ROOT=/home/aryamavmurthy/android-sdk/ndk/28.1.13356709 \
bazel build --config=android_arm64 //runtime/engine:litert_lm_advanced_main \
  --override_repository="litert=$(cd ../litert && pwd)" \
  --jobs=4 --local_resources=cpu=4 --local_resources=memory=8192 \
  --loading_phase_threads=2
```

**Step 2: Push the rebuilt runner and run the measured VTCM sweep**

Run:

```bash
python3 scripts/run_live_device_gemma270_npu_vtcm_sweep.py \
  --output-dir docs/reports/gemma270_npu_vtcm_sweep_20260316
```

**Step 3: Run the measured-VTCM hardware profile sweep**

Run:

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json \
  --npu-htp-sweep-report docs/reports/gemma270_npu_htp_full_sweep_20260316/report.json \
  --npu-vtcm-sweep-report docs/reports/gemma270_npu_vtcm_sweep_20260316/report.json
```

**Step 4: Run full verification**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: PASS.
