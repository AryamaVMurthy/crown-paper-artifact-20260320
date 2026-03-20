# Heterogeneous Cache-Aware Scheduler Paper Strengthening Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Strengthen the current SM8750 paper over the next few weeks by running targeted heterogeneous CPU/NPU, cache-state, and scheduling experiments, cleaning the manuscript around retained evidence only, and rewriting the paper around heterogeneous scheduling, cache/state, and support-aware runtime decisions.

**Architecture:** Keep the paper centered on the current claim and artifact base. Add only those experiments that strengthen heterogeneous scheduling decisions: win-region mapping, stage-ownership and handoff decomposition, reuse-aware resident-window scheduling, reset/thermal robustness, and NPU contention/VTCM-aware scheduling. Treat paper cleanup as a first-class workstream so unsupported or degenerate evidence is removed from primary visuals while real negative results remain bounded in text.

**Tech Stack:** Python experiment runners, adb/device execution, LiteRT/LiteRT-LM runtime, current scheduler/manifests/simulator code, report builders, LaTeX/PGFPlots paper pipeline, Beads persistent task graph.

---

### Task 1: Codify paper evidence policy

**Files:**
- Create: `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-paper-evidence-policy.md`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/retained_benchmark_inventory_20260317/report.json`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex`

**Step 1: Write the failing policy draft**

Document exact inclusion and exclusion rules:
- no incomplete or unsupported results in primary plots/tables
- no `NaN` or degenerate rows
- repeated or stability-backed results preferred
- real failures only in bounded text/limitations

**Step 2: Verify the policy draft is specific**

Run:
```bash
cd /home/aryamavmurthy/work/multiagent-heterogenous
rg -n "incomplete|unsupported|NaN|degenerate|repeated|limitations" docs/plans/2026-03-18-paper-evidence-policy.md
```

Expected:
- all core inclusion/exclusion terms are present

**Step 3: Commit**

```bash
git add docs/plans/2026-03-18-paper-evidence-policy.md
git commit -m "docs: define retained paper evidence policy"
```

### Task 2: Build heterogeneous win-region experiment matrix

**Files:**
- Create: `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-heterogeneous-win-region-matrix.md`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/retained_benchmark_inventory_20260317/report.json`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_knob_inventory_20260317/report.json`

**Step 1: Enumerate support-safe candidate cells**

Define matrix axes:
- workload family
- backend family
- state regime
- reuse distance
- request burst length
- prompt/output length buckets

**Step 2: Mark each cell as**
- already measured
- needs rerun
- unsupported
- low priority

**Step 3: Verify matrix completeness**

Run:
```bash
cd /home/aryamavmurthy/work/multiagent-heterogenous
rg -n "voice_assistant|multimodal_rag|vlm_one_shot|cold cache|warm cache|true reset|reuse distance" docs/plans/2026-03-18-heterogeneous-win-region-matrix.md
```

Expected:
- all retained workloads and state regimes listed

**Step 4: Commit**

```bash
git add docs/plans/2026-03-18-heterogeneous-win-region-matrix.md
git commit -m "docs: define heterogeneous win-region experiment matrix"
```

### Task 3: Add failing tests for heterogeneous stage-ownership reporting

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_build_heterogeneous_stage_ownership_report.py`
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/build_heterogeneous_stage_ownership_report.py`

**Step 1: Write failing tests**

Cover:
- stage rows with compute, setup, handoff, helper, cache fields
- pass-only filtering for retained paper rows
- summary identifying best ownership pattern per workload

**Step 2: Run test to verify it fails**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
python3 -m unittest scripts.tests.test_build_heterogeneous_stage_ownership_report -v
```

Expected:
- FAIL because builder does not exist yet

**Step 3: Implement minimal builder**

Create report builder that consumes measured JSON payloads and emits:
- JSON
- Markdown
- CSV for paper figures

**Step 4: Re-run tests**

Expected:
- PASS

**Step 5: Commit**

```bash
git add scripts/build_heterogeneous_stage_ownership_report.py scripts/tests/test_build_heterogeneous_stage_ownership_report.py
git commit -m "feat: add heterogeneous stage ownership report builder"
```

### Task 4: Run voice heterogeneous stage-ownership study

**Files:**
- Create or modify runner(s) in `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/`
- Output reports under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Define retained voice ownership candidates**

Candidates should be support-safe and bounded:
- Whisper CPU + Gemma CPU
- Whisper hybrid + Gemma CPU
- Whisper hybrid + Gemma hybrid if retained and stable

**Step 2: Measure stage-level timing decomposition**

Collect:
- stage compute time
- setup time
- helper CPU time
- cache contribution if visible

**Step 3: Build voice ownership report**

Use the stage-ownership builder.

**Step 4: Verify stability**

Run repeated trials and keep only stable retained rows.

**Step 5: Commit**

```bash
git add relevant/scripts relevant/tests docs/reports/<voice-report-dir>
git commit -m "feat: add voice heterogeneous ownership measurements"
```

### Task 5: Run multimodal RAG heterogeneous stage-ownership study

**Files:**
- Create or modify runner(s) in `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/`
- Output reports under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Define retained RAG ownership candidates**

Bound to support-safe combinations:
- FastVLM CPU or NPU
- retrieval CPU or GPU where retained
- Gemma CPU or hybrid NPU where retained

**Step 2: Measure decomposition**

Collect:
- per-stage compute
- setup/handoff cost
- cache/state effect

**Step 3: Build report**

Use the shared builder and emit paper-ready CSVs.

**Step 4: Repeated-run filter**

Exclude unstable or incomplete rows from primary output.

**Step 5: Commit**

```bash
git add relevant/scripts relevant/tests docs/reports/<rag-report-dir>
git commit -m "feat: add multimodal rag heterogeneous ownership measurements"
```

### Task 6: Add failing tests for reuse-aware resident-window scheduler logic

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_resident_window_scheduler.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`

**Step 1: Write failing tests**

Cover:
- resident-window open decision based on reuse value
- resident-window skip when cost dominates
- explicit eviction decision
- no silent fallback to always-warm

**Step 2: Run test to verify it fails**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
python3 -m unittest tests.test_resident_window_scheduler -v
```

Expected:
- FAIL because policy does not exist yet

**Step 3: Implement minimal planner changes**

Add bounded resident-window scoring without breaking existing scheduler behavior.

**Step 4: Re-run tests**

Expected:
- PASS

**Step 5: Commit**

```bash
git add scheduler/planner.py tests/test_resident_window_scheduler.py
git commit -m "feat: add reuse-aware resident window scheduler logic"
```

### Task 7: Evaluate resident-window scheduler against ablations

**Files:**
- Modify or add runner(s) in `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/`
- Output reports under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Define ablation set**

Compare:
- FIFO
- support-aware only
- cache-aware only
- always-warm
- reuse-aware resident-window
- offline bounded oracle

**Step 2: Run retained streams and service-window workloads**

Keep only support-safe and complete results.

**Step 3: Produce paper-ready report**

Metrics:
- mean
- p50
- p95
- regret
- warm-hit rate
- pass rate

**Step 4: Commit**

```bash
git add relevant/scripts relevant/tests docs/reports/<resident-window-report-dir>
git commit -m "feat: evaluate resident-window scheduler ablations"
```

### Task 8: Run reset and thermal robustness study

**Files:**
- Create runner(s) and report builder(s) under the execution worktree
- Add plan note in `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-reset-thermal-robustness.md`

**Step 1: Define regimes**

- cold boot
- cold cache
- warm cache
- true reset
- long-window drift

**Step 2: Collect repeated-run distributions**

Measure:
- mean
- p50
- p95
- request-index latency
- stability

**Step 3: Produce robustness report**

Primary output should be paper-ready and already filtered by evidence policy.

**Step 4: Commit**

```bash
git add docs/plans/2026-03-18-reset-thermal-robustness.md relevant/scripts relevant/tests docs/reports/<robustness-report-dir>
git commit -m "feat: add reset and thermal robustness study"
```

### Task 9: Run NPU contention and VTCM-aware study

**Files:**
- Add or modify runner(s) under the execution worktree
- Add report builder(s) and paper asset generation support

**Step 1: Define contention scenarios**

Examples:
- interleaved VLM and voice
- interleaved VLM and Gemma NPU-hybrid
- VTCM-constrained retained NPU candidates

**Step 2: Compare oblivious vs aware policies**

Need:
- contention-oblivious
- VTCM-oblivious
- contention-aware / VTCM-aware

**Step 3: Keep only retained stable scenarios**

Filter unsupported or degenerate rows.

**Step 4: Commit**

```bash
git add relevant/scripts relevant/tests docs/reports/<contention-report-dir>
git commit -m "feat: add NPU contention and VTCM-aware study"
```

### Task 10: Refresh simulator error decomposition

**Files:**
- Modify builder(s) in the execution worktree that generate simulator and retained bundle summaries
- Output report under `docs/reports/`

**Step 1: Add decomposition dimensions**

Split error into:
- support mismatch
- state mismatch
- handoff/transfer mismatch
- contention mismatch
- thermal/window drift mismatch where available

**Step 2: Verify decomposition is evidence-backed**

No invented attribution. Only measured or explicitly derived components.

**Step 3: Commit**

```bash
git add relevant/scripts relevant/tests docs/reports/<sim-decomp-report-dir>
git commit -m "feat: add simulator error decomposition report"
```

### Task 11: Regenerate retained paper figure and table assets

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/generate_sm8750_cases_latex_assets.py`
- Modify tests under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/`
- Update paper figures under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/figures/`

**Step 1: Add new figure/table assets**

Generate:
- heterogeneous win-region figure inputs
- handoff decomposition CSVs
- resident-window scheduler CSVs
- robustness distribution CSVs
- contention/VTCM CSVs

**Step 2: Enforce evidence policy in asset generation**

Explicitly filter:
- unsupported
- incomplete
- `NaN`
- degenerate rows

**Step 3: Update tests**

Verify filtered outputs and retained rows.

**Step 4: Commit**

```bash
git add scripts/generate_sm8750_cases_latex_assets.py scripts/tests docs/papers/sm8750_cases_20260316/figures
git commit -m "feat: regenerate retained heterogeneous paper assets"
```

### Task 12: Rewrite the manuscript around heterogeneous scheduling, cache, and state

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex`

**Step 1: Cut weak sections**

Demote or remove:
- weak inventory dumping
- flat knob clutter
- unsupported lane visuals
- incomplete service/persistent experiments from main results

**Step 2: Insert strengthened sections**

Add or rewrite:
- heterogeneous win-region section
- stage-ownership and handoff-cost section
- resident-window scheduler section
- robustness section
- limitations with bounded negative evidence

**Step 3: Rebuild paper**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```

Expected:
- successful compile
- no visible unsupported/degenerate rows in primary figures

**Step 4: Commit**

```bash
git add docs/papers/sm8750_cases_20260316/main.tex docs/papers/sm8750_cases_20260316/main.pdf docs/papers/sm8750_cases_20260316/figures
git commit -m "docs: rewrite paper around heterogeneous cache-aware scheduling"
```

### Task 13: Final paper verification and visual layout pass

**Files:**
- Rendered paper outputs in `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/`

**Step 1: Render page images**

Use Poppler or existing render flow to produce page images/contact sheets.

**Step 2: Inspect manually**

Check:
- no overlaps
- no clipped tables
- no unreadable plots
- no unsupported/degenerate rows slipped into figures

**Step 3: Write final verification note**

Create:
- `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-paper-final-verification-note.md`

**Step 4: Commit**

```bash
git add docs/plans/2026-03-18-paper-final-verification-note.md
git commit -m "docs: verify final heterogeneous scheduler paper layout and evidence"
```

## Beads graph to create

- `paper-hetero-01`: Define retained paper evidence policy
- `paper-hetero-02`: Build heterogeneous win-region experiment matrix
- `paper-hetero-03`: Run voice heterogeneous stage-ownership study
- `paper-hetero-04`: Run multimodal RAG heterogeneous stage-ownership study
- `paper-hetero-05`: Implement reuse-aware resident-window scheduler
- `paper-hetero-06`: Evaluate resident-window scheduler ablations
- `paper-hetero-07`: Run reset and thermal robustness study
- `paper-hetero-08`: Run NPU contention and VTCM-aware study
- `paper-hetero-09`: Refresh simulator error decomposition
- `paper-hetero-10`: Regenerate retained figure/table assets
- `paper-hetero-11`: Rewrite manuscript around heterogeneous scheduling claim
- `paper-hetero-12`: Final paper verification and layout pass

## Dependency order

- `paper-hetero-02` depends on `paper-hetero-01`
- `paper-hetero-03` depends on `paper-hetero-02`
- `paper-hetero-04` depends on `paper-hetero-02`
- `paper-hetero-05` depends on `paper-hetero-01`
- `paper-hetero-06` depends on `paper-hetero-05`
- `paper-hetero-07` depends on `paper-hetero-05`
- `paper-hetero-08` depends on `paper-hetero-02`
- `paper-hetero-09` depends on `paper-hetero-03`, `paper-hetero-04`, and `paper-hetero-08`
- `paper-hetero-10` depends on `paper-hetero-06`, `paper-hetero-07`, `paper-hetero-08`, and `paper-hetero-09`
- `paper-hetero-11` depends on `paper-hetero-10`
- `paper-hetero-12` depends on `paper-hetero-11`
