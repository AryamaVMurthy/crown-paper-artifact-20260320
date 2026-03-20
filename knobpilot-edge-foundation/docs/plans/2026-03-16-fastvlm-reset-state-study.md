# FastVLM Reset-State Study Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a direct live-device FastVLM reset-state study that measures CPU versus NPU latency, pass rate, and crash behavior under explicit runtime resets before every run.

**Architecture:** Reuse the retained live scheduler candidate manifests and `run_manifest_pipeline(...)`, but force `runtime_reset_stage_ids=("fastvlm.cpu", "fastvlm.npu")` on every run so the study measures true reset-heavy behavior instead of scheduler-state-only hotness. Emit machine-readable and paper-facing reports with fail-fast error rows instead of aborting the whole study on the first crash.

**Tech Stack:** Python CLI scripts, existing KnobPilot executor/manifests, unittest, live adb/device execution.

---

### Task 1: Add failing tests for the new reset-state study script

**Files:**
- Create: `scripts/tests/test_run_live_device_fastvlm_reset_state_study.py`
- Reference: `scripts/tests/test_run_live_device_fastvlm_warm_state_study.py`

**Step 1: Write the failing test**
- Cover summary generation for mixed pass/fail rows, including best reset manifest and crash counts.
- Cover report emission for JSON/Markdown/HTML.
- Cover CLI execution to prove every manifest run passes `runtime_reset_stage_ids=("fastvlm.cpu", "fastvlm.npu")`.

**Step 2: Run test to verify it fails**

Run:
```bash
python3 -m unittest scripts.tests.test_run_live_device_fastvlm_reset_state_study -v
```

Expected: module import failure because the new script does not exist yet.

### Task 2: Implement the reset-state study script

**Files:**
- Create: `scripts/run_live_device_fastvlm_reset_state_study.py`

**Step 1: Write minimal implementation**
- Reuse the retained VLM candidate manifests: `vlm-one-shot-cpu-small`, `vlm-one-shot-npu-small`.
- Add a safe manifest runner that records explicit error rows instead of aborting the whole study.
- Force runtime resets on every run with `runtime_reset_stage_ids=("fastvlm.cpu", "fastvlm.npu")`.
- Emit `report.json`, `report.md`, and `report.html`.

**Step 2: Run targeted tests**

Run:
```bash
python3 -m unittest scripts.tests.test_run_live_device_fastvlm_reset_state_study -v
```

Expected: PASS.

### Task 3: Execute the study on device and preserve evidence

**Files:**
- Output: `docs/reports/fastvlm_reset_state_study_20260316/`

**Step 1: Run the live study**

Run:
```bash
python3 scripts/run_live_device_fastvlm_reset_state_study.py \
  --output-dir docs/reports/fastvlm_reset_state_study_20260316 \
  --repeat-count 3
```

**Step 2: Verify generated artifacts**
- Confirm `report.json`, `report.md`, `report.html`, and per-run logs exist.
- Confirm the report captures pass/fail counts, crash/error rows, and best reset manifest.

### Task 4: Update paper-facing surfaces

**Files:**
- Modify: `README.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`

**Step 1: Add bounded claims only**
- Record the reset-state study metrics exactly as measured.
- If CPU crashes or NPU wins under reset, state that directly.
- If results are mixed, preserve the mixed outcome.

**Step 2: Run regression tests**

Run:
```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: PASS.
