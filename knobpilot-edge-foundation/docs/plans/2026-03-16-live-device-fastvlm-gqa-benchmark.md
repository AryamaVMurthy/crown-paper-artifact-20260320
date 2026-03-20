# Live Device FastVLM GQA Benchmark Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a reusable script that runs a broader FastVLM GQA benchmark directly on the connected SM8750 device, emits structured artifacts, and produces a larger device-backed benchmark slice beyond the current end-to-end bundle.

**Architecture:** Reuse the verified FastVLM NPU path and benchmark-side GQA matcher already wired in `executor/device_workloads.py`, but expose them through a standalone script under `scripts/` with configurable sample count or sample IDs. The script should emit JSON, Markdown, and HTML summaries plus per-case rows, so broader benchmark evidence can be generated without re-running the full KnobPilot end-to-end pipeline.

**Tech Stack:** Python 3.12, unittest, adb-backed device execution, FastVLM LiteRT NPU runtime, benchmark-side GQA matcher from `Liquid_benchmarking_image tokens pruning`.

---

### Task 1: Add failing tests for the standalone benchmark script

**Files:**
- Create: `scripts/tests/test_run_live_device_fastvlm_gqa_study.py`

**Step 1: Write the failing test**

Add tests for:
- deterministic sample selection by `--sample-n`
- report generation for JSON/Markdown/HTML outputs
- summary metric computation for `correct`, `incorrect`, `accuracy`, and latency means

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_fastvlm_gqa_study -v
```

Expected: FAIL because the script does not exist yet.

**Step 3: Write minimal implementation**

No implementation in this task.

**Step 4: Run test to verify it still fails for the expected reason**

Run the same command again and confirm the missing-script failure.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 2: Implement the standalone benchmark script

**Files:**
- Create: `scripts/run_live_device_fastvlm_gqa_study.py`
- Test: `scripts/tests/test_run_live_device_fastvlm_gqa_study.py`

**Step 1: Write the failing test**

Use the tests from Task 1 as the red state.

**Step 2: Run test to verify it fails**

Run:

```bash
python3 -m unittest scripts.tests.test_run_live_device_fastvlm_gqa_study -v
```

Expected: FAIL because the module and helpers do not exist.

**Step 3: Write minimal implementation**

Implement:
- CLI arguments:
  - `--output-dir`
  - `--sample-n`
  - `--sample-ids`
  - `--minimum-accuracy`
- helper functions for:
  - loading the broader deterministic GQA study sample list
  - slicing it by count or explicit ids
  - running the verified FastVLM NPU path per case
  - scoring with the benchmark-side matcher
  - emitting JSON, Markdown, and HTML reports

Fail fast behavior:
- missing device -> explicit error
- missing matcher module -> explicit error
- missing sample image -> explicit error
- benchmark accuracy below floor -> explicit failure status in report, not a silent success

**Step 4: Run test to verify it passes**

Run the same command and confirm it passes.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 3: Integrate docs and benchmark usage notes

**Files:**
- Modify: `README.md`
- Modify: `docs/runbooks/knobpilot_edge_foundation.md`
- Modify: `docs/reports/knobpilot_foundation_status_20260316.md`

**Step 1: Write the failing test**

No new automated doc test.

**Step 2: Run existing tests to verify red/green safety**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: PASS before doc edits.

**Step 3: Write minimal implementation**

Document:
- standalone script usage
- current measured study baseline (`20` cases, `0.60` accuracy, `0.55` floor)
- larger benchmark artifact locations once generated

**Step 4: Run tests to verify docs did not break code paths**

Run the same commands and confirm they still pass.

**Step 5: Commit**

Skip commit during active implementation batch.

### Task 4: Run a larger live-device benchmark slice and verify artifacts

**Files:**
- Generate: `docs/reports/fastvlm_live_device_gqa_benchmark_20260316/`

**Step 1: Run the standalone benchmark**

Run:

```bash
python3 scripts/run_live_device_fastvlm_gqa_study.py \
  --output-dir docs/reports/fastvlm_live_device_gqa_benchmark_20260316 \
  --sample-n 50 \
  --minimum-accuracy 0.55
```

Expected:
- a `50`-case device-backed benchmark slice
- explicit `correct`, `incorrect`, and `accuracy`
- JSON, Markdown, and HTML outputs

**Step 2: Review generated artifacts**

Check:
- `report.json`
- `report.md`
- `report.html`

**Step 3: Re-run core verification**

Run:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
```

Expected: all tests pass.

**Step 4: Commit**

Skip commit during active implementation batch.
