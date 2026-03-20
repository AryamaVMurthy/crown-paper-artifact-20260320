# FastVLM and Gemma1B Cache Sweep plus Smart Preload Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add Gemma270-style cache sweeps for FastVLM and Gemma1B, add a toggleable smart warm-cache preload path, rerun retained workload baselines with preload on/off, and publish exact speedup comparisons.

**Architecture:** Reuse the existing three-state cache-sweep contract already implemented for Gemma270, extend it to FastVLM and Gemma1B with model-specific cache observability, and keep preload as a separate explicit control path. Feed the resulting measurements back into workload-level reports and scheduler/profile artifacts without hiding unsupported or flat outcomes.

**Tech Stack:** Python experiment runners, LiteRT-LM runtime/config surfaces, Android/adb device execution, checked-in report builders, JSON/Markdown/HTML artifacts, existing scheduler/measured-bundle scripts.

---

### Task 1: Audit the current cache and preload surfaces

**Files:**
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma270_cpu_cache_sweep.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma270_npu_cache_sweep.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_fastvlm_warm_state_study.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_voice_assistant_warm_state_study.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/plans/2026-03-16-cache-sweep-implementation.md`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/runbooks/knobpilot_edge_foundation.md`

**Step 1: Write the audit note**

Create a short markdown note summarizing:
- what is already reusable from Gemma270
- what is missing for FastVLM
- what is missing for Gemma1B
- where preload should hook in

Save it to:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/plans/2026-03-17-fastvlm-gemma1b-cache-audit.md`

**Step 2: Verify the note references the exact entry points**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
rg -n "FastVLM|gemma1b|cache sweep|warm state|preload" docs/plans/2026-03-17-fastvlm-gemma1b-cache-audit.md
```

Expected:
- note includes all four model families and both cache and preload concepts

**Step 3: Commit**

```bash
git add docs/plans/2026-03-17-fastvlm-gemma1b-cache-audit.md
git commit -m "docs: audit cache and preload surfaces for FastVLM and Gemma1B"
```

### Task 2: Add failing tests for reusable cache-sweep helpers

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_model_cache_sweep_common.py`
- Modify if needed: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma270_cpu_cache_sweep.py`
- Modify if needed: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma270_npu_cache_sweep.py`

**Step 1: Write failing tests**

Cover:
- valid cache-state ordering and handling
- build-marker enforcement for `cold_cache`
- load-marker enforcement for `warm_cache`
- summary generation requiring both `cold_cache` and `warm_cache`
- consistent report payload schema

**Step 2: Run test to verify it fails**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_model_cache_sweep_common -v
```

Expected:
- FAIL because the common helper does not exist yet

**Step 3: Implement the minimal helper module**

Create:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/model_cache_sweep_common.py`

Move generic logic there:
- cache marker validation
- row normalization
- summary building
- report rendering helpers

**Step 4: Repoint Gemma270 scripts to the helper**

Keep behavior identical.

**Step 5: Run tests**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_model_cache_sweep_common -v
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_gemma270_cpu_cache_sweep -v
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_gemma270_npu_cache_sweep -v
```

Expected:
- PASS

**Step 6: Commit**

```bash
git add scripts/model_cache_sweep_common.py scripts/tests/test_model_cache_sweep_common.py scripts/run_live_device_gemma270_cpu_cache_sweep.py scripts/run_live_device_gemma270_npu_cache_sweep.py
git commit -m "refactor: extract reusable model cache sweep helpers"
```

### Task 3: Add failing tests for FastVLM cache sweeps

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_device_fastvlm_cache_sweeps.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_fastvlm_warm_state_study.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_fastvlm_reset_state_study.py`

**Step 1: Write failing tests**

Cover:
- manifest selection for `vlm-one-shot-cpu-small` and `vlm-one-shot-npu-small`
- `nocache`, `cold_cache`, `warm_cache` run generation
- explicit reset for `cold_cache`
- fail-fast if cache markers are absent
- report schema parity with Gemma270 sweeps

**Step 2: Run test to verify it fails**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_fastvlm_cache_sweeps -v
```

Expected:
- FAIL because the FastVLM cache-sweep scripts do not exist yet

**Step 3: Implement the CPU and NPU FastVLM sweep runners**

Create:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_fastvlm_cpu_cache_sweep.py`
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_fastvlm_npu_cache_sweep.py`

Requirements:
- use the retained VLM manifests only
- use explicit cache dirs per backend
- expose `--baseline-cache-state`
- emit JSON/Markdown/HTML reports
- fail if cache observability is missing or inconsistent

**Step 4: Run tests**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_fastvlm_cache_sweeps -v
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_fastvlm_warm_state_study -v
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_fastvlm_reset_state_study -v
```

Expected:
- PASS

**Step 5: Commit**

```bash
git add scripts/run_live_device_fastvlm_cpu_cache_sweep.py scripts/run_live_device_fastvlm_npu_cache_sweep.py scripts/tests/test_run_live_device_fastvlm_cache_sweeps.py
git commit -m "feat: add FastVLM direct cache sweep runners"
```

### Task 4: Add failing tests for Gemma1B cache sweeps

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_device_gemma1b_cache_sweeps.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/device_workloads.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/workloads.py`

**Step 1: Write failing tests**

Cover:
- support-safe Gemma1B CPU and hybrid-NPU lane invocation
- three cache states
- cache marker checks
- summary schema

**Step 2: Run test to verify it fails**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_gemma1b_cache_sweeps -v
```

Expected:
- FAIL because Gemma1B sweep runners do not exist yet

**Step 3: Implement Gemma1B runners**

Create:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_cpu_cache_sweep.py`
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_device_gemma1b_npu_cache_sweep.py`

If device workload helpers are missing, add them in:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/device_workloads.py`

**Step 4: Run tests**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_live_device_gemma1b_cache_sweeps -v
```

Expected:
- PASS

**Step 5: Commit**

```bash
git add scripts/run_live_device_gemma1b_cpu_cache_sweep.py scripts/run_live_device_gemma1b_npu_cache_sweep.py scripts/tests/test_run_live_device_gemma1b_cache_sweeps.py executor/device_workloads.py
git commit -m "feat: add Gemma1B direct cache sweep runners"
```

### Task 5: Add failing tests for smart warm-cache preload control

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_model_preload_controller.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/device_workloads.py`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/manifests.py`

**Step 1: Write failing tests**

Cover:
- preload request list validation
- explicit preload off/on control
- preload timing capture
- explicit teardown/reset
- fail-fast preload error propagation

**Step 2: Run test to verify it fails**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_model_preload_controller -v
```

Expected:
- FAIL because the preload controller does not exist yet

**Step 3: Implement preload controller**

Create:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/model_preload_controller.py`

Responsibilities:
- preload selected models
- record preload duration and result
- verify warmed state if observable
- teardown when requested

**Step 4: Run tests**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_model_preload_controller -v
```

Expected:
- PASS

**Step 5: Commit**

```bash
git add scripts/model_preload_controller.py scripts/tests/test_model_preload_controller.py
git commit -m "feat: add explicit smart warm-cache preload controller"
```

### Task 6: Add end-to-end preload experiment runners

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_preload_vs_no_preload_workloads.py`
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_preload_vs_no_preload_workloads.py`
- Modify if needed: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/workloads.py`

**Step 1: Write the failing test**

Cover:
- runs retained workloads with `preload=off` and `preload=on`
- records first request and follow-up request latencies
- emits comparable summary tables

**Step 2: Run test to verify it fails**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_preload_vs_no_preload_workloads -v
```

Expected:
- FAIL because the runner does not exist yet

**Step 3: Implement minimal runner**

Include:
- preload toggle
- retained workloads only
- repeated run support for p50/p95 summary
- explicit failure if preload setup fails

**Step 4: Run tests**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_preload_vs_no_preload_workloads -v
```

Expected:
- PASS

**Step 5: Commit**

```bash
git add scripts/run_preload_vs_no_preload_workloads.py scripts/tests/test_run_preload_vs_no_preload_workloads.py
git commit -m "feat: add preload versus no-preload workload runner"
```

### Task 7: Run bounded live cache sweeps for all target lanes

**Files:**
- Use outputs under: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Run Gemma270 reference sweeps**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_live_device_gemma270_cpu_cache_sweep.py --output-dir docs/reports/gemma270_cpu_cache_sweep_20260317_refresh
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_live_device_gemma270_npu_cache_sweep.py --output-dir docs/reports/gemma270_npu_cache_sweep_20260317_refresh
```

**Step 2: Run FastVLM sweeps**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_live_device_fastvlm_cpu_cache_sweep.py --output-dir docs/reports/fastvlm_cpu_cache_sweep_20260317
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_live_device_fastvlm_npu_cache_sweep.py --output-dir docs/reports/fastvlm_npu_cache_sweep_20260317
```

**Step 3: Run Gemma1B sweeps**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_live_device_gemma1b_cpu_cache_sweep.py --output-dir docs/reports/gemma1b_cpu_cache_sweep_20260317
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_live_device_gemma1b_npu_cache_sweep.py --output-dir docs/reports/gemma1b_npu_cache_sweep_20260317
```

**Step 4: Verify outputs exist and contain all three states**

Run:
```bash
python3 - <<'PY'
import json, pathlib
paths = [
    'docs/reports/gemma270_cpu_cache_sweep_20260317_refresh/report.json',
    'docs/reports/gemma270_npu_cache_sweep_20260317_refresh/report.json',
    'docs/reports/fastvlm_cpu_cache_sweep_20260317/report.json',
    'docs/reports/fastvlm_npu_cache_sweep_20260317/report.json',
    'docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json',
    'docs/reports/gemma1b_npu_cache_sweep_20260317/report.json',
]
for path in paths:
    payload = json.loads(pathlib.Path(path).read_text())
    states = [row['cache_state'] for row in payload['rows']]
    print(path, states, payload['summary']['status'])
PY
```

Expected:
- each report contains `nocache`, `cold_cache`, `warm_cache`
- each summary status is explicit

### Task 8: Run preload versus no-preload workload studies

**Files:**
- Outputs under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Run end-to-end retained workloads with preload off**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_preload_vs_no_preload_workloads.py --mode no_preload --output-dir docs/reports/preload_vs_no_preload_20260317_off
```

**Step 2: Run the same workloads with preload on**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 scripts/run_preload_vs_no_preload_workloads.py --mode smart_preload --output-dir docs/reports/preload_vs_no_preload_20260317_on
```

**Step 3: Verify comparison summary**

Run:
```bash
python3 - <<'PY'
import json, pathlib
for path in [
    'docs/reports/preload_vs_no_preload_20260317_off/report.json',
    'docs/reports/preload_vs_no_preload_20260317_on/report.json',
]:
    payload = json.loads(pathlib.Path(path).read_text())
    print(path, payload['summary'])
PY
```

Expected:
- explicit first-request and follow-up summaries exist for both modes

### Task 9: Refresh cache-aware scheduler/profile ingestion

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_knobpilot_hardware_profile_sweep.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/build_knobpilot_measured_bundle.py`
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/generate_sm8750_cases_latex_assets.py`
- Test: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_knobpilot_hardware_profile_sweep.py`

**Step 1: Add failing test coverage**

Ensure tests require:
- FastVLM and Gemma1B measured cache speedups can be loaded
- missing reports fail explicitly
- preload measurements are not silently merged into cache-state measurements

**Step 2: Run tests to verify failure**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
```

Expected:
- FAIL until ingestion is updated

**Step 3: Implement ingestion updates**

Add explicit support for:
- FastVLM CPU/NPU cache reports
- Gemma1B CPU/NPU cache reports
- preload comparison summaries as separate report inputs

**Step 4: Re-run tests**

Run:
```bash
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest scripts.tests.test_run_knobpilot_hardware_profile_sweep -v
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest discover -s scripts/tests -v
```

Expected:
- PASS

### Task 10: Rebuild reports and comparison artifacts

**Files:**
- Update generated reports under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`
- Update paper assets under `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/figures/`

**Step 1: Build machine-readable comparison summaries**

Create or refresh:
- cache state comparison tables for FastVLM, Gemma1B, Gemma270
- preload on/off first-request and steady-state tables
- workload-level speedup tables

**Step 2: Generate human-readable report**

Create:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-17-fastvlm-gemma1b-cache-preload-report.md`

Include:
- exact baseline latencies
- exact speedups
- pass/fail and unsupported lanes
- preload benefits and flat outcomes

**Step 3: Verify the generated report references exact artifacts**

Run:
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
rg -n "fastvlm|gemma1b|preload|warm_cache|nocache" docs/reports/2026-03-17-fastvlm-gemma1b-cache-preload-report.md
```

Expected:
- all new surfaces are referenced explicitly

### Task 11: Full verification

**Files:**
- whole execution worktree

**Step 1: Run Python test suites**

```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest discover -s tests -v
env -u PYTHONHOME -u PYTHONPATH python3 -m unittest discover -s scripts/tests -v
```

**Step 2: Sanity-check key report JSON files**

```bash
python3 - <<'PY'
import json, pathlib
paths = list(pathlib.Path('docs/reports').glob('*cache_sweep_20260317*/report.json'))
paths += list(pathlib.Path('docs/reports').glob('preload_vs_no_preload_20260317_*/report.json'))
for path in sorted(paths):
    payload = json.loads(path.read_text())
    print(path, payload.get('summary', {}).get('status', 'missing-summary'))
PY
```

**Step 3: Record actual verification results in the closing report**

Do not claim completion until the commands above have been run and read.

### Task 12: Final commit

**Step 1: Commit all code, tests, and docs**

```bash
git add scripts executor docs/plans docs/reports
git commit -m "feat: add FastVLM and Gemma1B cache sweeps plus smart preload experiments"
```
