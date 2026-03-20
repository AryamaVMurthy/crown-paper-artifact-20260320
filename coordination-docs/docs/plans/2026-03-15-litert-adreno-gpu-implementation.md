# LiteRT Adreno GPU Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** add explicit GPU backend selection to LiteRT-LM, verify Adreno OpenGL or WebGPU end to end on device, and update the benchmark report with the proven path.

**Architecture:** keep the current LiteRT-LM execution model intact and only add explicit GPU backend plumbing from command line settings to LiteRT GPU compilation options. Use the connected SM8750P as the acceptance environment for all GPU qualification.

**Tech Stack:** LiteRT-LM C++, LiteRT GPU options, Bazel Android build, adb on-device validation

---

### Task 1: Add explicit GPU backend setting

**Files:**
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/engine/litert_lm_settings.h`
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/engine/shared_flags.h`
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/engine/shared_flags.cc`
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/engine/litert_lm_advanced_main.cc`

**Step 1: Add a string setting and flag**
- Add `gpu_backend` to `LiteRtLmSettings`.
- Add `--gpu_backend` shared flag with accepted values documented as `auto|opencl|opengl|webgpu`.

**Step 2: Parse the flag**
- Thread the parsed value into `LiteRtLmSettings`.

**Step 3: Keep failure explicit**
- Do not add implicit fallback behavior for invalid values.
- Invalid values must return an explicit error.

### Task 2: Plumb GPU backend into executor settings

**Files:**
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/executor/llm_executor_settings.h`
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/executor/llm_executor_settings.cc`
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/engine/litert_lm_lib.cc`

**Step 1: Extend `GpuConfig`**
- Add a backend string field.
- Include it in debug printing.

**Step 2: Populate `GpuConfig`**
- Copy the new CLI setting into the main executor GPU config.
- Validate accepted values before execution.

### Task 3: Apply the backend choice in LiteRT GPU options

**Files:**
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/executor/llm_litert_compiled_model_executor.cc`

**Step 1: Map the explicit setting**
- `auto` or empty: do not force a backend.
- `opencl`: set `GpuOptions::Backend::kOpenCl`
- `opengl` or `gl`: set `GpuOptions::Backend::kOpenGl`
- `webgpu`: set `GpuOptions::Backend::kWebGpu`

**Step 2: Preserve explicit failure**
- Reject unknown values with a clear error.

### Task 4: Build and stage the new Android runner

**Files:**
- Reuse existing build outputs and device staging under `/home/aryamavmurthy/work/VLM_App/benchmarks/litert_matrix_20260314`

**Step 1: Build**
- Rebuild `//runtime/engine:litert_lm_advanced_main` for `android_arm64`.

**Step 2: Push**
- Push the new binary to `/data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main`.
- Keep GPU runtime libraries available in device `LD_LIBRARY_PATH`.

### Task 5: Run minimal Adreno qualification tests

**Files:**
- Write logs to `/home/aryamavmurthy/work/VLM_App/benchmarks/litert_matrix_20260314/logs`

**Step 1: Gemma OpenGL test**
- Run with:
  - `--backend=gpu`
  - `--gpu_backend=opengl`
  - `--gpu_external_tensor_mode=true`
  - `--sampler_backend=cpu`
  - `--sampler_handles_input=false`

**Step 2: FastVLM OpenGL test**
- Run with:
  - `--backend=gpu`
  - `--vision_backend=gpu`
  - `--gpu_backend=opengl`
  - `--gpu_external_tensor_mode=true`
  - `--sampler_backend=cpu`
  - `--sampler_handles_input=false`

**Step 3: WebGPU fallback experiment only if OpenGL fails**
- Same structure, but `--gpu_backend=webgpu`.

### Task 6: Benchmark and report only the working path

**Files:**
- Modify: `/home/aryamavmurthy/work/multiagent-heterogenous/reports/litert_matrix_20260314_status.md`

**Step 1: Record exact backend and flags**
- Include whether the final GPU lane is OpenCL, OpenGL, or WebGPU.

**Step 2: Record timings and outputs**
- Include benchmark metrics only for the path that passes without silent fallback.

**Step 3: Preserve failures explicitly**
- If OpenGL and WebGPU both fail, record that clearly instead of masking the issue.
