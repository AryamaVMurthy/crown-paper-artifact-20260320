# Comprehensive Experiment Paper Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build one detailed paper-style document that explains the full SM8750 Edge AI Lab effort end to end, from the earliest FastVLM runtime experiments through the verified LiteRT/STT bring-up and the KnobPilot measured/live-device closures.

**Architecture:** The paper will be a single Markdown artifact under `docs/reports/` that is grounded only in checked-in reports, logs, benchmark summaries, and generated status files. It will include explicit evidence references, measured tables, figure-style diagrams, methodology notes, failure analysis, and a reproducibility appendix.

**Tech Stack:** Markdown, checked-in report artifacts, Python one-off extraction helpers, repository reports under `docs/reports/`

---

### Task 1: Build the source inventory

**Files:**
- Create: `docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`
- Read: `docs/reports/2026-03-08-cases-fastvlm-progress.md`
- Read: `docs/reports/2026-03-08-fastvlm-budget-sweep.md`
- Read: `docs/reports/2026-03-08-fastvlm-intelligent-pruning.md`
- Read: `docs/reports/2026-03-08-fastvlm-overlap-blocker.md`
- Read: `docs/reports/2026-03-09-fastvlm-gqa-short-answer-results.md`
- Read: `docs/reports/verified_backend_matrix_20260315.md`
- Read: `docs/reports/litert_matrix_20260315_status_workspace.md`
- Read: `docs/reports/stt_matrix_20260315_workspace.md`
- Read: `docs/reports/knobpilot_measured_bundle_20260316/report.md`
- Read: `docs/reports/knobpilot_measured_bundle_20260316/simulator_verification.json`
- Read: `docs/reports/knobpilot_measured_bundle_20260316/workload_comparisons.json`
- Read: `docs/reports/knobpilot_end_to_end_live_20260316/live_device/report.md`
- Read: `docs/reports/knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md`
- Read: `docs/reports/fastvlm_live_device_gqa_benchmark_20260316/report.md`

**Step 1: Extract the measured facts**

Use one-off read commands and small JSON extraction helpers to collect:
- backend pass/fail matrix
- benchmark latencies
- speedups
- accuracy numbers
- holdout stability counts
- autoresearch loop counts

**Step 2: Verify each metric against source artifacts**

Cross-check every headline value against the source file where it appears. Prefer explicit JSON and benchmark summaries over prose-only interpretations.

### Task 2: Draft the paper structure

**Files:**
- Create: `docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`

**Step 1: Write the section scaffold**

Include:
- title and abstract
- device and software context
- experiment timeline
- methodology
- historical FastVLM experiments
- LiteRT model bring-up
- Whisper STT bring-up
- KnobPilot control-plane design
- measured/live-device validation
- limitations and lessons
- reproducibility appendix

**Step 2: Add figure-style diagrams and benchmark tables**

Use Markdown tables and Mermaid diagrams where appropriate. Every figure or table must be tied to measured repo artifacts.

### Task 3: Fill the paper with evidence-backed content

**Files:**
- Modify: `docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`

**Step 1: Add benchmark and method detail**

Document:
- experimental commands and artifact paths
- hybrid backend rules
- observability design
- acceptance criteria
- measured benchmark deltas and workload comparisons

**Step 2: Add failure analysis**

Include:
- GPU NaN / memory pressure findings
- overlap blocker
- semantic caveats on Gemma CPU
- explicit limits of the repo scope

### Task 4: Verify the generated paper

**Files:**
- Verify: `docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`

**Step 1: Check section coverage**

Run read/grep checks to confirm the paper includes:
- all model families
- CPU/GPU/NPU status
- STT
- KnobPilot
- autoresearch
- live-device and holdout evidence

**Step 2: Check citation coverage**

Run a final pass to ensure each headline section includes direct artifact references.
