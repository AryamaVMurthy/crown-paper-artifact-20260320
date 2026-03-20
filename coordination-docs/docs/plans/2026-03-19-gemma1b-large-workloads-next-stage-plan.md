# Gemma1B Large Workloads Next-Stage Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Re-center the next paper stage on `Gemma1B` as the primary large-model response engine, evaluate larger multi-model workloads where resident-window control and VTCM/HTP tuning are more meaningful, and only replace current paper workloads if new live evidence is stronger.

**Architecture:** The next stage keeps the same paper direction: resident-window execution-envelope control with causal state, phase ownership, and bounded hardware refinement. The main change is to promote `Gemma1B` from a strong isolated cache result into the primary response model inside larger end-to-end pipelines, then measure whether large multi-model envelopes produce stronger backed speedups than the current `voice_assistant` and `multimodal_rag` cases.

**Tech Stack:** Python scheduler/runtime, LiteRT/LiteRT-LM, existing device runner scripts, checked-in report builders, LaTeX paper pipeline, on-device QIDK SM8750 execution.

---

## Stage 0: Scope lock and success criteria

### Task 1: Write the scope note for this stage

**Files:**
- Create: `docs/reports/2026-03-19-gemma1b-large-workloads-scope.md`

**Step 1: Write the scope note**
- State that `Gemma1B` is the primary target model for the next stage.
- State that `Gemma270` remains allowed only as a bounded secondary lane or control comparison.
- State that no paper replacement happens without stronger live-device evidence.

**Step 2: Define success criteria explicitly**
- `Gemma1B`-centered large workload must beat the corresponding strong static baseline live on device.
- It must preserve bounded quality.
- It must improve either:
  - end-to-end latency over the current workload headline, or
  - strength of the paper story by making VTCM/HTP and resident-window control materially more central.
- Replacement threshold:
  - replace a current paper case only if the new case is both cleaner architecturally and stronger numerically.

**Step 3: Commit**
```bash
git add docs/reports/2026-03-19-gemma1b-large-workloads-scope.md
git commit -m "docs: define Gemma1B large-workload next-stage scope"
```

## Stage 1: Inventory the large Gemma1B-capable workload space

### Task 2: Build a precise inventory of existing large manifests

**Files:**
- Create: `scripts/build_gemma1b_large_workload_inventory.py`
- Create: `scripts/tests/test_build_gemma1b_large_workload_inventory.py`
- Output: `docs/reports/gemma1b_large_workload_inventory_20260319/report.md`

**Step 1: Write the failing test**
- Assert the inventory script finds manifests containing `gemma1b` in end-to-end pipelines.
- Assert it groups them by workload family and stage composition.

**Step 2: Run test to verify it fails**
```bash
python3 -m unittest scripts.tests.test_build_gemma1b_large_workload_inventory -v
```

**Step 3: Write minimal implementation**
- Parse checked-in report surfaces and manifest IDs.
- Group by:
  - workload family
  - stage sequence
  - backend ownership pattern
  - response-stage model
- Identify candidate large workloads already present, especially:
  - `fastvlm + gemma1b`
  - `whisper + gemma1b`
  - `fastvlm + embeddinggemma + gemma1b`
  - any combined image+retrieval+response or speech+retrieval+response lanes

**Step 4: Run test to verify it passes**
```bash
python3 -m unittest scripts.tests.test_build_gemma1b_large_workload_inventory -v
python3 scripts/build_gemma1b_large_workload_inventory.py --output-dir docs/reports/gemma1b_large_workload_inventory_20260319
```

**Step 5: Commit**
```bash
git add scripts/build_gemma1b_large_workload_inventory.py scripts/tests/test_build_gemma1b_large_workload_inventory.py docs/reports/gemma1b_large_workload_inventory_20260319/report.md
git commit -m "tools: inventory Gemma1B large workload candidates"
```

### Task 3: Select the top 2-3 large workloads to promote

**Files:**
- Create: `docs/reports/2026-03-19-gemma1b-large-workload-candidate-ranking.md`

**Step 1: Rank candidates by paper value**
Use these criteria:
- `Gemma1B` is the response stage
- multiple models are involved
- the workload is architecturally coherent for the paper
- resident-window state is plausibly useful
- VTCM/HTP could matter on the `gemma1b.npu` stage
- the workload can be closed live without unsupported overlap

**Step 2: Expected top candidates**
- `large_multimodal_rag_gemma1b`: `fastvlm + embeddinggemma + gemma1b`
- `large_voice_assistant_gemma1b`: `whisper + gemma1b`
- optional third candidate only if already supported cleanly:
  - `image_grounded_assistant_gemma1b` or another existing combined lane, not an invented workload

**Step 3: Commit**
```bash
git add docs/reports/2026-03-19-gemma1b-large-workload-candidate-ranking.md
git commit -m "docs: rank Gemma1B large workload candidates"
```

## Stage 2: Make Gemma1B NPU control first-class inside large workloads

### Task 4: Add a Gemma1B-specific combo bank report loader

**Files:**
- Modify: `scheduler/planner.py`
- Modify: `scheduler/profile_gate.py`
- Test: `tests/test_sparse_horizon_controller.py`
- Test: `tests/test_warm_set_scheduler.py`

**Step 1: Write the failing tests**
- Assert the planner can load and apply a `gemma1b.npu` HTP/VTCM combo bank as a first-class stage refinement.
- Assert this path is separate from `gemma270.npu` logic.

**Step 2: Run tests to verify they fail**
```bash
python3 -m unittest tests.test_sparse_horizon_controller tests.test_warm_set_scheduler -v
```

**Step 3: Implement minimal code**
- Treat `gemma1b.npu` combo surfaces as distinct from `gemma270.npu`.
- Export explicit selected metadata:
  - `selected_htp_mode`
  - `selected_vtcm_size_mb`
  - `selected_npu_combo_speedup`
  - `selected_profile_family_id`
- Fail open explicitly if no `gemma1b` combo surface exists.

**Step 4: Run tests to verify they pass**
```bash
python3 -m unittest tests.test_sparse_horizon_controller tests.test_warm_set_scheduler -v
python3 -m py_compile scheduler/planner.py scheduler/profile_gate.py
```

**Step 5: Commit**
```bash
git add scheduler/planner.py scheduler/profile_gate.py tests/test_sparse_horizon_controller.py tests/test_warm_set_scheduler.py
git commit -m "feat: add Gemma1B combo bank support for large workloads"
```

### Task 5: Add large-workload-aware lease gating

**Files:**
- Modify: `scheduler/planner.py`
- Modify: `eval/live_scheduler_streams.py`
- Test: `tests/test_live_scheduler_streams.py`
- Test: `tests/test_warm_set_scheduler.py`

**Step 1: Write the failing tests**
- Assert lease state is propagated for large `gemma1b` response stages.
- Assert large workloads expose resident-window decisions for the response stage, not only mixed manifest ranking.

**Step 2: Run tests to verify they fail**
```bash
python3 -m unittest tests.test_live_scheduler_streams tests.test_warm_set_scheduler -v
```

**Step 3: Write minimal implementation**
- Extend lease metadata propagation to large Gemma1B response stages.
- Record the gate decision separately for:
  - preload
  - resident-window keep/open/renew/evict
  - NPU combo activation
- Ensure there are no silent defaults if the state is missing.

**Step 4: Run tests to verify they pass**
```bash
python3 -m unittest tests.test_live_scheduler_streams tests.test_warm_set_scheduler -v
python3 -m py_compile eval/live_scheduler_streams.py scheduler/planner.py
```

**Step 5: Commit**
```bash
git add eval/live_scheduler_streams.py scheduler/planner.py tests/test_live_scheduler_streams.py tests/test_warm_set_scheduler.py
git commit -m "feat: propagate lease gating for large Gemma1B workloads"
```

## Stage 3: Define the exact experiment matrix before running device tests

### Task 6: Write the experiment matrix doc

**Files:**
- Create: `docs/plans/2026-03-19-gemma1b-large-workloads-experiment-matrix.md`

**Step 1: Define the workloads**
For each selected workload, list:
- manifest IDs
- stage ownership patterns
- primary baseline
- bounded quality checks
- which state regimes to test:
  - cold cache
  - warm cache
  - resident-window stream
  - reset-heavy holdout if structurally valid

**Step 2: Define the baseline set**
Always compare against:
- static CPU-heavy
- static hybrid/NPU-heavy
- placement-only
- cache-oblivious
- transfer-oblivious
- current selected paper winner if the workload is a replacement candidate

**Step 3: Define the ablations**
For each large workload, run:
- no lease gate
- no resident-window
- no phase-ownership gate
- no HTP/VTCM combo refinement
- no sparse-horizon family gate

**Step 4: Define replacement rule**
- replace a current paper workload only if:
  - the new workload is larger and cleaner architecturally,
  - the selected policy wins live against strong baselines,
  - the gain is stronger than the current paper case, or the mechanism story is materially deeper.

**Step 5: Commit**
```bash
git add docs/plans/2026-03-19-gemma1b-large-workloads-experiment-matrix.md
git commit -m "docs: define Gemma1B large workload experiment matrix"
```

## Stage 4: Run the highest-value new live experiments first

### Task 7: Implement the large multimodal RAG Gemma1B runner

**Files:**
- Create: `scripts/run_live_large_multimodal_rag_gemma1b.py`
- Create: `scripts/tests/test_run_live_large_multimodal_rag_gemma1b.py`

**Step 1: Write the failing test**
- Assert the script emits:
  - selected manifest
  - candidate set
  - predicted metrics
  - actual metrics
  - lease action
  - selected HTP/VTCM combo
  - quality result

**Step 2: Run test to verify it fails**
```bash
python3 -m unittest scripts.tests.test_run_live_large_multimodal_rag_gemma1b -v
```

**Step 3: Write minimal implementation**
- Reuse the existing live scheduler execution path.
- Keep the runner specific to the chosen large RAG manifests.
- Output a report JSON/MD in `docs/reports/`.

**Step 4: Run test to verify it passes**
```bash
python3 -m unittest scripts.tests.test_run_live_large_multimodal_rag_gemma1b -v
python3 -m py_compile scripts/run_live_large_multimodal_rag_gemma1b.py
```

**Step 5: Run the live experiment**
- Run the bounded suite on device.
- Record actual latency, p95, stability, and bounded quality.

**Step 6: Commit**
```bash
git add scripts/run_live_large_multimodal_rag_gemma1b.py scripts/tests/test_run_live_large_multimodal_rag_gemma1b.py docs/reports/<new-report-dir>
git commit -m "feat: add live large multimodal RAG Gemma1B evaluation"
```

### Task 8: Implement the large voice assistant Gemma1B runner

**Files:**
- Create: `scripts/run_live_large_voice_assistant_gemma1b.py`
- Create: `scripts/tests/test_run_live_large_voice_assistant_gemma1b.py`

**Step 1: Write the failing test**
- Assert the same decision and result fields as Task 7.

**Step 2: Run test to verify it fails**
```bash
python3 -m unittest scripts.tests.test_run_live_large_voice_assistant_gemma1b -v
```

**Step 3: Write minimal implementation**
- Reuse the same scheduler path.
- Keep the runner focused on supported `whisper + gemma1b` manifests.

**Step 4: Run test to verify it passes**
```bash
python3 -m unittest scripts.tests.test_run_live_large_voice_assistant_gemma1b -v
python3 -m py_compile scripts/run_live_large_voice_assistant_gemma1b.py
```

**Step 5: Run the live experiment**
- Run the bounded suite on device.
- Record actual latency, p95, stability, and bounded quality.

**Step 6: Commit**
```bash
git add scripts/run_live_large_voice_assistant_gemma1b.py scripts/tests/test_run_live_large_voice_assistant_gemma1b.py docs/reports/<new-report-dir>
git commit -m "feat: add live large voice assistant Gemma1B evaluation"
```

## Stage 5: VTCM/HTP saturation and interaction on Gemma1B inside large workloads

### Task 9: Add a workload-level Gemma1B combo sweep runner

**Files:**
- Create: `scripts/run_live_gemma1b_large_workload_combo_sweep.py`
- Create: `scripts/tests/test_run_live_gemma1b_large_workload_combo_sweep.py`

**Step 1: Write the failing test**
- Assert the sweep reports per-workload rows across:
  - HTP mode
  - VTCM size
  - actual latency
  - bounded quality
  - best point

**Step 2: Run test to verify it fails**
```bash
python3 -m unittest scripts.tests.test_run_live_gemma1b_large_workload_combo_sweep -v
```

**Step 3: Write minimal implementation**
- Sweep only the bounded supported combinations.
- Use the already-supported HTP/VTCM env wiring.
- Fail fast if a chosen workload lacks a `gemma1b.npu` response stage.

**Step 4: Run test to verify it passes**
```bash
python3 -m unittest scripts.tests.test_run_live_gemma1b_large_workload_combo_sweep -v
python3 -m py_compile scripts/run_live_gemma1b_large_workload_combo_sweep.py
```

**Step 5: Run the live sweep**
- Prioritize the single strongest large workload from Tasks 7-8 first.
- Keep a compact matrix to avoid wasting device time.

**Step 6: Commit**
```bash
git add scripts/run_live_gemma1b_large_workload_combo_sweep.py scripts/tests/test_run_live_gemma1b_large_workload_combo_sweep.py docs/reports/<new-report-dir>
git commit -m "feat: add Gemma1B large-workload combo sweep"
```

## Stage 6: Replacement decision and paper gate

### Task 10: Write the replacement decision report

**Files:**
- Create: `docs/reports/2026-03-19-gemma1b-workload-replacement-decision.md`

**Step 1: Compare current vs new paper candidates**
For each current headline case, compare:
- current paper workload
- new large Gemma1B workload
- baseline
- selected plan
- actual latency
- p95
- bounded quality
- state sensitivity
- mechanism clarity for the paper

**Step 2: Make the replacement decision explicitly**
- `keep current` if the new workload is weaker or noisier.
- `replace current` only if the new workload is stronger and cleaner.

**Step 3: Commit**
```bash
git add docs/reports/2026-03-19-gemma1b-workload-replacement-decision.md
git commit -m "docs: record Gemma1B large workload replacement decision"
```

### Task 11: Update the paper only if replacement is justified

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex`
- Rebuild: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.pdf`

**Step 1: Update only the backed sections**
- abstract
- workload table and figures
- causal ablation table
- results sections
- conclusion

**Step 2: Rebuild and verify**
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdfinfo main.pdf | sed -n '1,20p'
```

**Step 3: Commit**
```bash
git add /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.pdf
git commit -m "paper: promote Gemma1B large workloads if backed"
```

## Recommended execution order
1. Stage 0-1 immediately.
2. Stage 2 before any new live run.
3. Run Task 7 first.
4. Run Task 8 only if Task 7 is not already a clear paper upgrade.
5. Run Task 9 only on the best new Gemma1B workload, not across the whole matrix.
6. Do Task 11 only if the replacement report clearly says the new workloads are stronger.

## Key current observations that motivate this plan
- The paper still foregrounds `gemma270` in several NPU refinement paragraphs and in the current voice/RAG tuning story.
- The repo already contains larger `fastvlm + embeddinggemma + gemma1b` workload surfaces, so there is real same-direction headroom without inventing new benchmark families.
- The biggest paper-risk is replacing clean current evidence with bigger but noisier workloads. This plan avoids that by gating replacement on stronger live data, not on preference.

