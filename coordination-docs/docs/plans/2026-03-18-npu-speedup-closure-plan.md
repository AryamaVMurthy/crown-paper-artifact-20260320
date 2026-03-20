# NPU Speedup Closure Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Close the pending NPU optimization branch with verified live `gemma1b` tuning, retained NPU-first voice/RAG variants, and a paper update that includes only passing CPU/NPU results.

**Architecture:** Reuse the existing device runners and live scheduler harness, extend the missing `gemma1b` NPU tuning coverage with HTP/combo sweeps, run retained NPU-first end-to-end variants only around already-supported winners, then update the paper tables/claims with verified speedups and bounded rejections. The branch must remain fail-fast: any unstable or non-passing run is rejected rather than silently promoted.

**Tech Stack:** Python, unittest, device-side Litert/QNN runners, LaTeX, JSON/Markdown report generators.

---

### Task 1: Audit and lock the measured starting point

**Files:**
- Modify: `docs/plans/2026-03-18-npu-speedup-closure-plan.md`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/backend_win_region_20260318/report.json`

**Step 1: Record the existing verified baselines**

Capture the current best verified CPU and NPU numbers in the working notes before changing code.

**Step 2: Verify the pending `req32` result exists**

Run:

```bash
test -f /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/hierarchical_cache_scheduler_gemma_req32_20260318/report.json
```

Expected: exit code `0`

**Step 3: Summarize the retained starting state**

Write down which branches are already accepted and which are still pending.

### Task 2: Add failing tests for the missing `gemma1b` NPU HTP/combo sweeps

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_device_gemma1b_npu_htp_sweep.py`
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_device_gemma1b_npu_combo_sweep.py`

**Step 1: Write the failing HTP sweep test**

Assert that the script can parse modes, call the underlying device runner, and emit a summary.

**Step 2: Run the HTP test to verify it fails**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma1b_npu_htp_sweep -v
```

Expected: fail because the script does not exist yet.

**Step 3: Write the failing combo sweep test**

Assert that the script can sweep HTP mode and VTCM size jointly and compute the best combination.

**Step 4: Run the combo test to verify it fails**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma1b_npu_combo_sweep -v
```

Expected: fail because the script does not exist yet.

### Task 3: Implement the `gemma1b` NPU HTP/combo sweep scripts

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_npu_htp_sweep.py`
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_npu_combo_sweep.py`

**Step 1: Implement the minimal HTP sweep**

Mirror the `gemma270` HTP sweep shape using `_run_gemma1b_npu`.

**Step 2: Run the HTP test to verify it passes**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma1b_npu_htp_sweep -v
```

Expected: pass.

**Step 3: Implement the minimal combo sweep**

Sweep `HTP mode x VTCM size` and compute the best passing row against a named baseline.

**Step 4: Run the combo test to verify it passes**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_gemma1b_npu_combo_sweep -v
```

Expected: pass.

### Task 4: Run the deeper `gemma1b` NPU live sweeps

**Files:**
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_htp_sweep_20260318/`
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/`

**Step 1: Run the HTP sweep**

**Step 2: Inspect pass rate and best mode**

Reject immediately if any row fails.

**Step 3: Run the combo sweep around the retained VTCM winner**

**Step 4: Record the best passing speedup**

Keep only if the result is stable and better than the existing `1.285257x` VTCM-only point.

### Task 5: Add failing tests for retained NPU-first voice/RAG variant runners

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_npu_first_pipeline_variants.py`

**Step 1: Write failing tests for voice and RAG retained-variant selection**

Cover:
- `voice_assistant` NPU-side tuning around `gemma270.npu`
- `multimodal_rag` NPU-side tuning around `fastvlm.npu` and `gemma270.npu`

**Step 2: Run the test to verify it fails**

Run:

```bash
python3 -m unittest scripts.tests.test_run_npu_first_pipeline_variants -v
```

Expected: fail because the runner does not exist yet.

### Task 6: Implement retained NPU-first voice/RAG variant runner

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_npu_first_pipeline_variants.py`

**Step 1: Implement minimal retained-variant execution**

Run only bounded variants around the already-retained winners:
- voice: `voice-assistant-hybrid-small` with NPU tuning variations
- RAG: `multimodal-rag-mixed-cpu` with NPU tuning variations

**Step 2: Run the unit test to verify it passes**

Run:

```bash
python3 -m unittest scripts.tests.test_run_npu_first_pipeline_variants -v
```

Expected: pass.

### Task 7: Run live NPU-first voice/RAG retained variants

**Files:**
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_npu_first_variants_20260318/`
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/rag_npu_first_variants_20260318/`

**Step 1: Run the voice retained-variant sweep**

**Step 2: Run the RAG retained-variant sweep**

**Step 3: Compare against the strongest retained baseline**

Keep only passing variants with a clear speedup and no stability loss.

### Task 8: Build an NPU keep/reject summary

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-npu-speedup-closure.md`

**Step 1: Summarize accepted results**

Include:
- `gemma1b.npu` VTCM/HTP/combo winner
- retained voice/RAG NPU-first results if they survive

**Step 2: Summarize rejected results**

Include any non-passing or flat HTP/profile branches.

### Task 9: Update the paper

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex`

**Step 1: Update the result tables and prose**

Add only verified CPU/NPU totals and accepted keep/reject wording.

**Step 2: Keep citations scholarly only**

Do not add repo artifacts to the bibliography.

**Step 3: Rebuild the PDF**

Run the full LaTeX build sequence and ensure it succeeds.

### Task 10: Verification

**Files:**
- Verify only

**Step 1: Run targeted unit tests**

Run:

```bash
python3 -m unittest \
  scripts.tests.test_run_live_device_gemma1b_npu_htp_sweep \
  scripts.tests.test_run_live_device_gemma1b_npu_combo_sweep \
  scripts.tests.test_run_npu_first_pipeline_variants \
  tests.test_cache_opportunity_profiler \
  tests.test_hierarchical_cache_scheduler \
  scripts.tests.test_run_hierarchical_cache_scheduler -v
```

**Step 2: Compile touched Python files**

Run:

```bash
python3 -m py_compile \
  /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_npu_htp_sweep.py \
  /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_npu_combo_sweep.py \
  /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_npu_first_pipeline_variants.py
```

**Step 3: Rebuild and inspect the paper**

Run the existing LaTeX build and confirm the PDF refreshes successfully.
