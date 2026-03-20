# Knob Sweep Simulator Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add an end-to-end KnobPilot sweep pipeline that exhaustively enumerates the current feasible knob combinations, scores them under multiple runtime states, emits benchmark artifacts, and surfaces the strongest hardware-level speedups and optimization targets.

**Architecture:** Reuse the existing stage registry, discrete variant catalog, measured artifact ingestion, simulator, and scheduler. Add one sweep layer that generates exhaustive feasible manifests per workload, runs the simulator across multiple runtime states, aggregates the full surface into JSON/CSV/Markdown/HTML, and records the best-by-latency, best-by-score, and Pareto-like candidates without introducing hidden fallbacks.

**Tech Stack:** Python, existing KnobPilot modules under `executor/`, `simulator/`, `scheduler/`, `eval/`, CLI scripts under `scripts/`, unittest

---

### Task 1: Add failing tests for the exhaustive sweep surface

**Files:**
- Create: `tests/test_knob_sweep.py`
- Test: `tests/test_knob_sweep.py`

**Step 1: Write the failing generator-count test**

Cover:
- workload-specific manifest generation exists
- `vlm_one_shot` count matches the registry/catalog cross-product
- `voice_assistant` count matches the current feasible stage/variant cross-product
- `multimodal_rag` count matches the current feasible stage/variant cross-product

**Step 2: Write the failing summary/report test**

Cover:
- scenario summary contains best-by-latency and best-by-score manifests
- rows include flattened stage/variant/knob data
- report writer emits `summary.json`, `surface.csv`, `report.md`, and `report.html`

**Step 3: Run the new tests to confirm RED**

Run:

```bash
python3 -m unittest tests.test_knob_sweep -v
```

Expected: failure because the sweep module does not exist yet.

### Task 2: Implement the sweep module

**Files:**
- Create: `eval/knob_sweep.py`
- Modify: `tests/test_knob_sweep.py`

**Step 1: Implement workload templates and scenario definitions**

Add explicit workload templates using the current verified stage registry only.

**Step 2: Implement exhaustive manifest generation**

Generate all feasible manifests across:
- `vlm_one_shot`
- `voice_assistant`
- `multimodal_rag`

Use only the existing verified stage lanes and current catalog variants.

**Step 3: Implement sweep evaluation and summaries**

Add:
- full row generation for all manifests and scenarios
- best-by-score and best-by-latency summaries
- baseline-vs-best speedup summaries
- Pareto-like filtering for latency/quality/memory tradeoffs

**Step 4: Implement report emission**

Emit:
- `summary.json`
- `surface.csv`
- `report.md`
- `report.html`

### Task 3: Add the CLI and integrate with the measured workflow

**Files:**
- Create: `scripts/run_knobpilot_knob_sweep.py`
- Create: `scripts/tests/test_run_knobpilot_knob_sweep.py`

**Step 1: Write the failing CLI test**

Cover:
- CLI emits the expected files
- output includes the three workloads
- summary exposes scenario count and total manifest count

**Step 2: Run the CLI test to confirm RED**

Run:

```bash
python3 -m unittest scripts.tests.test_run_knobpilot_knob_sweep -v
```

**Step 3: Implement the minimal CLI**

The CLI should:
- ingest the measured repo context
- build registry/catalog
- fit the simulator
- run the sweep
- emit artifacts to the requested output dir

### Task 4: Run the real sweep and update repo docs

**Files:**
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`
- Output: `docs/reports/knobpilot_knob_sweep_20260316/`

**Step 1: Run the new CLI**

Run:

```bash
python3 scripts/run_knobpilot_knob_sweep.py \
  --output-dir docs/reports/knobpilot_knob_sweep_20260316
```

**Step 2: Inspect the generated benchmark surface**

Record:
- total manifests evaluated
- runtime scenarios
- best-by-score and best-by-latency manifests
- strongest measured or simulated speedups versus CPU baselines

**Step 3: Update the README and runbook**

Add the new benchmark surface and the key headline findings.

### Task 5: Verify everything

**Files:**
- Verify: `tests/test_knob_sweep.py`
- Verify: `scripts/tests/test_run_knobpilot_knob_sweep.py`
- Verify: `docs/reports/knobpilot_knob_sweep_20260316/`

**Step 1: Run the targeted new tests**

```bash
python3 -m unittest tests.test_knob_sweep -v
python3 -m unittest scripts.tests.test_run_knobpilot_knob_sweep -v
```

**Step 2: Run the full verification suite**

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

**Step 3: Confirm the output artifact exists**

Check:
- `docs/reports/knobpilot_knob_sweep_20260316/summary.json`
- `docs/reports/knobpilot_knob_sweep_20260316/surface.csv`
- `docs/reports/knobpilot_knob_sweep_20260316/report.md`
- `docs/reports/knobpilot_knob_sweep_20260316/report.html`
