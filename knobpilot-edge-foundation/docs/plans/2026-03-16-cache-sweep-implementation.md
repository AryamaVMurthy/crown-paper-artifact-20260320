# Cache Sweep Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a measured LiteRT-LM cache-hot versus cold-start sweep for `gemma270.cpu` and `gemma270.npu`, then integrate the measured cache results into the KnobPilot hardware-profile surface.

**Architecture:** Expose an explicit `--cache_dir` flag in the LiteRT-LM CLI, thread it through `LiteRtLmSettings -> CreateEngineSettings -> ExecutorSettingsBase`, then build bounded device-side sweeps that compare `nocache`, `cold_cache`, and `warm_cache` for the retained Gemma270 CPU and NPU lanes. Finally, ingest the measured speedups into the simulator-backed hardware-profile sweep and refresh the repo reports/docs.

**Tech Stack:** Python, LiteRT-LM C++, adb, unittest, Bazel, JSON/Markdown/HTML reporting.

---

### Task 1: Add a failing runtime test for explicit cache directory wiring

**Files:**
- Modify: `third_party/litert-lm/runtime/executor/llm_executor_settings_test.cc`
- Modify: `third_party/litert-lm/runtime/engine/engine_settings_test.cc`
- Modify: `third_party/litert-lm/runtime/engine/shared_flags.cc`
- Modify: `third_party/litert-lm/runtime/engine/shared_flags.h`
- Modify: `third_party/litert-lm/runtime/engine/litert_lm_settings.h`
- Modify: `third_party/litert-lm/runtime/engine/litert_lm_advanced_main.cc`
- Modify: `third_party/litert-lm/runtime/engine/litert_lm_lib.cc`

**Step 1: Write the failing test**

Add tests that assert:

- explicit `cache_dir` is preserved in engine settings when `disable_cache=false`
- `disable_cache=true` still overrides explicit `cache_dir` and forces `:nocache`

**Step 2: Run test to verify it fails**

Run:

```bash
touch runtime/executor/qualcomm_npu_options.cc
bazel test //runtime/engine:engine_settings_test
```

Expected:
- FAIL because the new `cache_dir` surface does not exist yet

**Step 3: Write minimal implementation**

Add:

- `cache_dir` to `LiteRtLmSettings`
- `--cache_dir` flag in shared flags and advanced main
- `CreateEngineSettings` handling with explicit precedence:
  - `disable_cache` first
  - else `cache_dir` if provided

**Step 4: Run test to verify it passes**

Run:

```bash
touch runtime/executor/qualcomm_npu_options.cc
bazel test //runtime/engine:engine_settings_test
```

Expected:
- PASS

### Task 2: Add failing Python tests for cache-mode device execution

**Files:**
- Modify: `tests/test_device_workloads.py`
- Modify: `executor/device_workloads.py`

**Step 1: Write the failing test**

Add tests that assert:

- CPU gemma helper injects `--cache_dir=<path>` when requested
- CPU gemma helper injects `--disable_cache=true` for nocache mode
- NPU gemma helper injects the same surfaces
- device-side cache cleanup helper emits explicit `rm -rf` on the requested directory

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest tests.test_device_workloads.DeviceWorkloadsTest -v
```

Expected:
- FAIL because the helper APIs and commands do not support cache control yet

**Step 3: Write minimal implementation**

Extend the device helpers with:

- `cache_dir: str | None`
- `disable_cache: bool`

Add:

- a bounded adb cleanup helper for cache directories
- log parsing helpers for observed cache mode and cache-build/load markers

**Step 4: Run test to verify it passes**

Run:

```bash
python3 -m unittest tests.test_device_workloads.DeviceWorkloadsTest -v
```

Expected:
- PASS

### Task 3: Add failing tests and scripts for measured CPU/NPU cache sweeps

**Files:**
- Create: `scripts/run_live_device_gemma270_cpu_cache_sweep.py`
- Create: `scripts/run_live_device_gemma270_npu_cache_sweep.py`
- Create: `scripts/tests/test_run_live_device_gemma270_cpu_cache_sweep.py`
- Create: `scripts/tests/test_run_live_device_gemma270_npu_cache_sweep.py`

**Step 1: Write the failing tests**

Add tests that assert:

- each sweep emits rows for `nocache`, `cold_cache`, and `warm_cache`
- summary picks the fastest state
- warm-vs-cold speedup is computed
- reports emit JSON/Markdown/HTML

**Step 2: Run tests to verify they fail**

Run:

```bash
python3 -m unittest \
  scripts.tests.test_run_live_device_gemma270_cpu_cache_sweep \
  scripts.tests.test_run_live_device_gemma270_npu_cache_sweep -v
```

Expected:
- FAIL because the scripts do not exist yet

**Step 3: Write minimal implementation**

Implement bounded sweeps that:

- choose a dedicated cache directory per backend
- delete it before the cold-cache run
- run cold-cache and warm-cache back-to-back on the same directory
- fail fast on invalid output or missing cache observability

**Step 4: Run tests to verify they pass**

Run:

```bash
python3 -m unittest \
  scripts.tests.test_run_live_device_gemma270_cpu_cache_sweep \
  scripts.tests.test_run_live_device_gemma270_npu_cache_sweep -v
```

Expected:
- PASS

### Task 4: Add failing tests for measured cache-profile ingestion

**Files:**
- Modify: `eval/hardware_profile_sweep.py`
- Modify: `scripts/run_knobpilot_hardware_profile_sweep.py`
- Modify: `tests/test_hardware_profile_sweep.py`
- Modify: `scripts/tests/test_run_knobpilot_hardware_profile_sweep.py`

**Step 1: Write the failing test**

Add tests that assert:

- measured cache speedups can be loaded from CPU/NPU cache sweep reports
- new measured cache profiles are created
- measured cache profiles participate in the sweep summary

**Step 2: Run tests to verify they fail**

Run:

```bash
python3 -m unittest \
  tests.test_hardware_profile_sweep \
  scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
```

Expected:
- FAIL because cache sweep ingestion is not implemented yet

**Step 3: Write minimal implementation**

Add:

- measured cache speedup loaders
- `measured_cpu_cache_warm`
- `measured_npu_cache_warm`
- CLI args for CPU/NPU cache sweep reports

**Step 4: Run tests to verify they pass**

Run:

```bash
python3 -m unittest \
  tests.test_hardware_profile_sweep \
  scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
```

Expected:
- PASS

### Task 5: Run bounded host verification and rebuild the Android runner if needed

**Files:**
- Modify if needed: `third_party/litert-lm/runtime/engine/*`

**Step 1: Run focused host verification**

Run:

```bash
python3 -m unittest \
  tests.test_device_workloads \
  tests.test_hardware_profile_sweep \
  scripts.tests.test_run_live_device_gemma270_cpu_cache_sweep \
  scripts.tests.test_run_live_device_gemma270_npu_cache_sweep \
  scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
touch runtime/executor/qualcomm_npu_options.cc
bazel test //runtime/engine:engine_settings_test
```

Expected:
- all PASS

**Step 2: Rebuild Android binary**

Run:

```bash
ANDROID_NDK_HOME=/home/aryamavmurthy/android-sdk/ndk/28.1.13356709 \
ANDROID_NDK_ROOT=/home/aryamavmurthy/android-sdk/ndk/28.1.13356709 \
bazel build --config=android_arm64 //runtime/engine:litert_lm_advanced_main \
  --override_repository="litert=$(cd ../litert && pwd)" \
  --jobs=4 --local_resources=cpu=4 --local_resources=memory=8192 --loading_phase_threads=2
```

Expected:
- PASS

**Step 3: Push binary and verify on-device file health**

Run:

```bash
adb push bazel-bin/runtime/engine/litert_lm_advanced_main /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main
adb shell ls -l /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main
```

Expected:
- non-zero size

### Task 6: Run bounded live CPU and NPU cache sweeps

**Files:**
- Produce: `docs/reports/gemma270_cpu_cache_sweep_20260316/*`
- Produce: `docs/reports/gemma270_npu_cache_sweep_20260316/*`

**Step 1: Run CPU sweep**

Run:

```bash
python3 scripts/run_live_device_gemma270_cpu_cache_sweep.py \
  --output-dir docs/reports/gemma270_cpu_cache_sweep_20260316
```

**Step 2: Run NPU sweep**

Run:

```bash
python3 scripts/run_live_device_gemma270_npu_cache_sweep.py \
  --output-dir docs/reports/gemma270_npu_cache_sweep_20260316
```

**Step 3: Verify outputs manually**

Check:

- all rows pass
- warm-cache rows are semantically valid
- cache markers in logs match the requested state

### Task 7: Run measured cache-aware hardware profile sweep and refresh docs

**Files:**
- Produce: `docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316/*`
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`
- Modify: `docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`

**Step 1: Run hardware profile sweep**

Run:

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json \
  --npu-htp-sweep-report docs/reports/gemma270_npu_htp_full_sweep_20260316/report.json \
  --npu-vtcm-sweep-report docs/reports/gemma270_npu_vtcm_sweep_20260316/report.json \
  --npu-hvx-sweep-report docs/reports/gemma270_npu_hvx_sweep_20260316/report.json \
  --cpu-cache-sweep-report docs/reports/gemma270_cpu_cache_sweep_20260316/report.json \
  --npu-cache-sweep-report docs/reports/gemma270_npu_cache_sweep_20260316/report.json
```

**Step 2: Update docs truthfully**

Document:

- measured CPU warm-cache speedup or negative result
- measured NPU warm-cache speedup or negative result
- whether measured cache profiles change any workload winner

**Step 3: Run final verification**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
touch runtime/executor/qualcomm_npu_options.cc
bazel test //runtime/engine:engine_settings_test
```

Expected:
- all PASS

### Task 8: Clean transient artifacts

**Step 1: Remove Python cache artifacts**

Run:

```bash
find . -type d -name '__pycache__' -prune -exec rm -rf {} +
find . -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete
```

**Step 2: Verify cleanup**

Run:

```bash
find . -type d -name '__pycache__' | wc -l
find . -type f \( -name '*.pyc' -o -name '*.pyo' \) | wc -l
```

Expected:
- both `0`
