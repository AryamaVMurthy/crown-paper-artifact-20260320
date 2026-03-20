# LiteRT Tri-Backend Qualification Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Qualify the selected LiteRT/LiteRT-LM models on the connected SM8750 device across CPU, GPU, and NPU, where hybrid execution is acceptable only if the model's main execution path runs on the requested backend.

**Architecture:** Keep the work on the critical path: unblock the LiteRT-LM Android binary build, validate executor routing and backend-specific artifact compatibility on-device, then benchmark only verified lanes. Report every failure explicitly with root cause, logs, and next action instead of masking broken paths.

**Tech Stack:** LiteRT, LiteRT-LM, Qualcomm QNN/QAIRT 2.4x, Android arm64 via Bazel, `adb`, Hugging Face model artifacts, Markdown reports.

---

### Task 1: Unblock the LiteRT-LM Android binary build

**Files:**
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/executor/llm_litert_compiled_model_executor.cc`
- Reference: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/executor/vision_litert_compiled_model_executor.cc`

**Step 1: Reproduce the failing build**

Run: `bazel build --config=android_arm64 //runtime/engine:litert_lm_advanced_main --override_repository="litert=$(cd ../litert && pwd)"`
Expected: FAIL on the new `Backend::NPU` branch with a `litert::Expected<void>` vs `absl::StatusOr` mismatch.

**Step 2: Apply the minimal fix**

Replace the local `RETURN_IF_ERROR(...)` call around `ConfigureDefaultQualcommNpuLiteRtOptions(...)` with LiteRT's native `LITERT_RETURN_IF_ERROR(...)` so the branch uses the same error propagation contract as the vision executors.

**Step 3: Rebuild**

Run: `bazel build --config=android_arm64 //runtime/engine:litert_lm_advanced_main --override_repository="litert=$(cd ../litert && pwd)"`
Expected: PASS.

### Task 2: Validate the generic static NPU fallback for small SLMs

**Files:**
- Modify: `/home/aryamavmurthy/work/VLM_App/third_party/litert-lm/runtime/executor/llm_litert_compiled_model_executor_factory.cc`
- Verify with logs under: `/home/aryamavmurthy/work/VLM_App/benchmarks/litert_matrix_20260314/logs/`

**Step 1: Push the rebuilt binary**

Run: `adb push /home/aryamavmurthy/work/VLM_App/third_party/litert-lm/bazel-bin/runtime/engine/litert_lm_advanced_main /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main`
Expected: PASS.

**Step 2: Run the small SLM on NPU**

Run the `tiny_garden.litertlm` FunctionGemma probe with backend `npu`, correct `LD_LIBRARY_PATH`, and quoted `ADSP_LIBRARY_PATH`.
Expected: Either PASS with explicit generic static-NPU routing, or FAIL with a new root-cause log after signature discovery.

**Step 3: Record the exact behavior**

If it fails, do not add hidden fallback. Capture the new failure signature in the report with `fallback_reason` and the next corrective action.

### Task 3: Re-qualify all verified model lanes

**Files:**
- Verify logs under: `/home/aryamavmurthy/work/VLM_App/benchmarks/litert_matrix_20260314/logs/`
- Update report: `/home/aryamavmurthy/work/multiagent-heterogenous/reports/litert_matrix_20260314_status.md`

**Step 1: Re-run strict prompts**

Run strict prompt checks for:
- `Gemma3-1B-IT` on CPU and NPU
- `FastVLM-0.5B` on CPU and NPU
- `embeddinggemma` retrieval on CPU and GPU
- `FunctionGemma 270M` on CPU, GPU, and NPU

Expected: Only backend/model combinations that pass exact expectations remain marked as working.

**Step 2: Benchmark verified lanes**

Run timing/profiling commands for each passing lane and collect prefill/decode or retrieval timings into dedicated log files.

**Step 3: Update the organized report**

Record:
- current pass/fail matrix
- hybrid backend composition where applicable
- artifact access blockers
- raw log references
- benchmark summaries

### Task 4: Finish with evidence only

**Files:**
- Update: `/home/aryamavmurthy/work/multiagent-heterogenous/reports/litert_matrix_20260314_status.md`

**Step 1: Verify no success claims are unbacked**

Run the exact commands referenced in the report and confirm the logs exist.

**Step 2: Leave broken paths explicit**

Any remaining GPU or NPU failures must stay marked broken with root cause and next corrective action.
