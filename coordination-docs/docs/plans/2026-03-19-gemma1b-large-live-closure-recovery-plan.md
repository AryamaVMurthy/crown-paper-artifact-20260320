# Gemma1B Large Live Closure Recovery Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Restore the Qualcomm device, run the pending Gemma1B-large live probes, compare the fresh backed results against the current paper cases, and update the CASES paper only if the new Gemma1B-large evidence is stronger.

**Architecture:** The code and paper-fit work are already complete. The only missing stage is a fresh live-device closure for the large Gemma1B voice and RAG probes. This plan therefore treats USB/adb recovery as the first gate, live-device validation as the second gate, and paper mutation as the final gate.

**Tech Stack:** adb, Linux USB sysfs, Python unittest, existing SM8750 live runners, LaTeX/pdflatex.

---

### Task 1: Re-verify the current blocker state

**Files:**
- Read: `docs/reports/2026-03-19-adb-device-blocker.md`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-19-gemma1b-large-workload-control-plane-update.md`

**Step 1: Confirm the blocker note still matches reality**

Run:

```bash
adb devices -l || true
lsusb
dmesg | tail -n 80
```

Expected:
- if blocked, `adb devices -l` is empty
- Qualcomm device absent from `lsusb`
- kernel log still shows `usb 3-1` enumeration failure or no fresh attach

**Step 2: Update the blocker note only if the evidence changed**

If the evidence is unchanged, do not rewrite the note.

If the evidence changed, update:

- `docs/reports/2026-03-19-adb-device-blocker.md`

with the fresh absolute-date evidence.

**Step 3: Verify the note**

Run:

```bash
sed -n '1,260p' docs/reports/2026-03-19-adb-device-blocker.md
```

Expected:
- explicit root-cause evidence
- no unsupported speculation

### Task 2: Restore the device link before any experiment work

**Files:**
- Read: `docs/reports/2026-03-19-adb-device-blocker.md`

**Step 1: Use the least risky recovery action available**

Preferred order:

1. physical replug of the Qualcomm device
2. stable cable / port swap if the same port continues to error
3. root-capable USB port disable/enable if physical replug is unavailable

**Step 2: Verify the device is really back**

Run:

```bash
adb devices -l
adb shell pm list instrumentation | head
```

Expected:
- `adb devices -l` shows serial `b360f38e`
- instrumentation listing works instead of `no devices/emulators found`

**Step 3: Stop immediately if the device is not back**

Do not run any live scheduler experiment until the two checks above pass.

### Task 3: Re-verify the Gemma1B-large runner path before live runs

**Files:**
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_scheduler_streams.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_large_workload_inventory_20260319/report.md`

**Step 1: Run the focused verification suite**

Run:

```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
python3 -m unittest \
  tests.test_sparse_horizon_controller \
  tests.test_warm_set_scheduler \
  tests.test_live_scheduler_streams \
  scripts.tests.test_run_live_scheduler_streams \
  scripts.tests.test_build_gemma1b_large_workload_inventory -v
python3 -m py_compile \
  scheduler/profile_gate.py \
  scheduler/planner.py \
  scripts/run_live_scheduler_streams.py \
  scripts/build_gemma1b_large_workload_inventory.py
```

Expected:
- all tests pass
- py_compile exits 0

**Step 2: Verify the policy families still exist**

Run:

```bash
rg -n "gemma1b_large_voice_probe|gemma1b_large_rag_probe" \
  /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_scheduler_streams.py
```

Expected:
- both policy families present

### Task 4: Run the Gemma1B-large voice probe

**Files:**
- Read: `docs/plans/2026-03-19-gemma1b-large-workloads-experiment-matrix.md`

**Step 1: Launch the live voice probe**

Run:

```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
python3 scripts/run_live_scheduler_streams.py \
  --scenario voice_repeat_hot \
  --policy-family gemma1b_large_voice_probe
```

Expected:
- report directory produced without adb/device errors
- policies include:
  - `scheduler_gemma1b_large_voice_only`
  - `static_retained_voice`
  - `static_large_gemma1b_npu`
  - `static_large_gemma1b_cpu`

**Step 2: Extract the actual winner and latency spread**

Record:
- selected winner
- p50 / p95 latency if present
- mean latency
- bounded-quality outcome

**Step 3: Compare against the current retained voice case**

Gate:
- only promote if the Gemma1B-large voice result is stronger and clean

### Task 5: Run the Gemma1B-large RAG probe

**Files:**
- Read: `docs/plans/2026-03-19-gemma1b-large-workloads-experiment-matrix.md`

**Step 1: Launch the live RAG probe**

Run:

```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
python3 scripts/run_live_scheduler_streams.py \
  --scenario rag_repeat_hot \
  --policy-family gemma1b_large_rag_probe
```

Expected:
- report directory produced without adb/device errors
- policies include:
  - `scheduler_gemma1b_large_rag_probe`
  - `static_retained_rag`
  - `static_large_gemma1b_rag`

**Step 2: Extract the actual winner and latency spread**

Record:
- selected winner
- p50 / p95 latency if present
- mean latency
- bounded-quality outcome

**Step 3: Compare against the current retained RAG case**

Gate:
- only promote if the Gemma1B-large RAG result is stronger and clean

### Task 6: Write the Gemma1B-large live closure report

**Files:**
- Create: `docs/reports/2026-03-19-gemma1b-large-live-closure.md`

**Step 1: Write the report with explicit evidence**

Include:
- exact report paths
- exact policies run
- exact metrics
- whether each case replaces the current retained case
- what remains weaker and therefore stays demoted

**Step 2: Verify the report**

Run:

```bash
sed -n '1,260p' docs/reports/2026-03-19-gemma1b-large-live-closure.md
```

Expected:
- only backed claims
- no paper wording yet

### Task 7: Update the paper only if the live closure is stronger

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex`
- Read: `docs/reports/2026-03-19-gemma1b-paper-fit-map.md`

**Step 1: Re-check the fit map before editing**

Read the fit map and apply only the sections whose replacement condition is now satisfied.

**Step 2: Replace Gemma270-heavy slots only where Gemma1B-large live evidence is stronger**

Candidate sections:
- abstract
- retained execution lanes table
- causal control axes table
- main NPU refinement paragraph/table
- cache-state / knob-analysis discussion
- conclusion

**Step 3: Do not replace anything weaker**

If Gemma270 remains the stronger backed NPU refinement in any section, keep it.

### Task 8: Rebuild and verify the paper

**Files:**
- Verify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.pdf`

**Step 1: Rebuild**

Run:

```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
pdfinfo main.pdf
```

Expected:
- successful build
- refreshed PDF metadata

**Step 2: Verify the edited pages visually**

Render or inspect the pages containing the replaced Gemma1B/Gemma270 sections.

**Step 3: Report final state**

State:
- what changed
- what was measured
- exact metrics
- what remains uncertain

