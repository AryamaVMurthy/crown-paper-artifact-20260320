# Bounded Cache Scheduler Search Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Run a bounded, fair live search over cache-aware and warm-aware scheduler combinations, then retain only combinations that show significant repeated speedup over the strongest baseline.

**Architecture:** Use the corrected rotating isolated holdout harness as the only source of retained live comparisons. Start from the current bounded scheduler families and expand only along measured cache, warm-state, and first-order knob axes. Record every result, but promote only combinations that survive repeated live comparison and clear the keep threshold.

**Tech Stack:** Python, existing live scheduler runner, existing device executor, checked-in calibration reports, JSON/Markdown report generation.

---

### Task 1: Finish the fairness baseline for `voice_repeat_hot`

**Files:**
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_baseline_rotating_isolated_holdout_20260318/holdout_report.json`
- Read: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_policy_rotating_isolated_holdout_20260318/holdout_report.json`
- Update: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-set-cache-scheduler.md`

**Step 1: Read the completed fair voice reports**

Run:
```bash
python3 - <<'PY'
import json, pathlib
for rel in [
    'docs/reports/voice_baseline_rotating_isolated_holdout_20260318/holdout_report.json',
    'docs/reports/voice_policy_rotating_isolated_holdout_20260318/holdout_report.json',
]:
    path = pathlib.Path(rel)
    print(path)
    print(json.dumps(json.loads(path.read_text()), indent=2)[:4000])
PY
```

Expected: both reports parse and show mean totals for the policy families.

**Step 2: Write down the fair conclusions**

Document:
- whether `cache_aware` beats `cache_oblivious`
- whether preload-family gains survive fairness
- whether voice-only is still worth pursuing

**Step 3: Save the updated research note**

Use `apply_patch` to update:
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-set-cache-scheduler.md`

**Step 4: Verify the note exists and contains the new fair results**

Run:
```bash
rg -n "rotating isolated|cache_oblivious|warmset_preload" /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-set-cache-scheduler.md
```

**Step 5: Commit**

```bash
git add /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-set-cache-scheduler.md
git commit -m "docs: record fair voice scheduler comparison"
```

### Task 2: Add a reusable experiment driver for bounded scheduler search

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_bounded_cache_scheduler_search.py`
- Test: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_bounded_cache_scheduler_search.py`
- Reuse: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_scheduler_streams.py`
- Reuse: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/live_scheduler_streams.py`

**Step 1: Write the failing test**

Test behaviors:
- builds a bounded matrix of scenarios and policy families
- rejects unknown search families
- routes all retained runs through `run_rotating_isolated_live_scheduler_stream_holdout`
- writes a summary JSON/Markdown report

**Step 2: Run test to verify it fails**

Run:
```bash
python3 -m unittest scripts.tests.test_run_bounded_cache_scheduler_search -v
```

Expected: FAIL because the new driver does not exist yet.

**Step 3: Write minimal implementation**

Implement:
- scenario selection
- policy family selection
- fair-harness execution
- report aggregation
- promotion-threshold tagging

**Step 4: Run test to verify it passes**

Run:
```bash
python3 -m unittest scripts.tests.test_run_bounded_cache_scheduler_search -v
```

**Step 5: Commit**

```bash
git add scripts/run_bounded_cache_scheduler_search.py scripts/tests/test_run_bounded_cache_scheduler_search.py
git commit -m "feat: add bounded cache scheduler search driver"
```

### Task 3: Define the bounded candidate families explicitly in code

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_scheduler_streams.py`
- Test: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_scheduler_streams.py`

**Step 1: Write the failing test**

Add test cases for:
- selection of mixed-focused policy families
- selection of cache-only / knob-only / placement-only subsets
- no accidental inclusion of preload-only families unless explicitly requested

**Step 2: Run only the new tests**

```bash
python3 -m unittest scripts.tests.test_run_live_scheduler_streams -v
```

Expected: FAIL on the new selection behavior.

**Step 3: Implement minimal family builders**

Add helpers that return bounded policy tuples for:
- `baseline_core`
- `mixed_sparse_search`
- `rag_sparse_search`
- `voice_diagnostic_only`

**Step 4: Run tests**

```bash
python3 -m unittest scripts.tests.test_run_live_scheduler_streams -v
```

**Step 5: Commit**

```bash
git add scripts/run_live_scheduler_streams.py scripts/tests/test_run_live_scheduler_streams.py
git commit -m "feat: add bounded scheduler search families"
```

### Task 4: Run the mixed-default fair search first

**Files:**
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_default_bounded_search_20260318/`

**Step 1: Run the baseline core family**

Run:
```bash
python3 scripts/run_bounded_cache_scheduler_search.py \
  --scenario mixed_default \
  --family baseline_core \
  --repeat-count 3 \
  --cooldown-seconds 1.0 \
  --output-dir docs/reports/mixed_default_bounded_search_20260318
```

Expected: a completed fair holdout report with:
- cache-aware
- cache-oblivious
- static isolated best

**Step 2: Inspect strongest baseline**

Record the fastest mean policy among those three.

**Step 3: If no policy clears `>=10%` over static, expand mixed sparse search**

Run:
```bash
python3 scripts/run_bounded_cache_scheduler_search.py \
  --scenario mixed_default \
  --family mixed_sparse_search \
  --repeat-count 3 \
  --cooldown-seconds 1.0 \
  --output-dir docs/reports/mixed_default_bounded_search_20260318
```

**Step 4: Verify outputs**

Run:
```bash
python3 - <<'PY'
import json, pathlib
path = pathlib.Path('docs/reports/mixed_default_bounded_search_20260318/summary.json')
print(json.dumps(json.loads(path.read_text()), indent=2)[:4000])
PY
```

**Step 5: Commit only after the summary is stable**

```bash
git add docs/reports/mixed_default_bounded_search_20260318
git commit -m "exp: run fair mixed-default scheduler search"
```

### Task 5: Expand only if mixed-default does not clear the threshold

**Files:**
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_cache_pressure_bounded_search_20260318/`
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/rag_repeat_hot_bounded_search_20260318/`

**Step 1: Run `mixed_cache_pressure`**

Use the same baseline core then sparse search order.

**Step 2: If still below threshold, run `rag_repeat_hot`**

Use only the bounded sparse search family.

**Step 3: Reject weak families immediately**

If a family:
- fails to beat strongest baseline
- degrades pass rate
- depends on non-executing mechanisms

then record and stop expanding that branch.

**Step 4: Commit after each scenario closes**

```bash
git add docs/reports/<scenario>_bounded_search_20260318
git commit -m "exp: run fair <scenario> scheduler search"
```

### Task 6: Promote only significant wins into a final report

**Files:**
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/build_significant_scheduler_wins_report.py`
- Create: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_build_significant_scheduler_wins_report.py`
- Output: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/significant_scheduler_wins_20260318/`

**Step 1: Write the failing test**

Require:
- loads bounded search outputs
- retains only results meeting the keep threshold
- annotates strongest beaten baseline
- emits empty-but-explicit report if no result clears threshold

**Step 2: Run test to verify failure**

```bash
python3 -m unittest scripts.tests.test_build_significant_scheduler_wins_report -v
```

**Step 3: Implement minimal builder**

**Step 4: Run the test**

```bash
python3 -m unittest scripts.tests.test_build_significant_scheduler_wins_report -v
```

**Step 5: Build the report**

Run:
```bash
python3 scripts/build_significant_scheduler_wins_report.py \
  --output-dir docs/reports/significant_scheduler_wins_20260318
```

**Step 6: Commit**

```bash
git add scripts/build_significant_scheduler_wins_report.py scripts/tests/test_build_significant_scheduler_wins_report.py docs/reports/significant_scheduler_wins_20260318
git commit -m "feat: summarize significant scheduler wins"
```

### Task 7: Update the paper-facing status only with retained wins

**Files:**
- Modify: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-set-cache-scheduler.md`
- Modify: `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-cache-aware-resident-scheduler-loop.md`

**Step 1: Add only retained results**

Record:
- scenario
- winning policy
- strongest baseline beaten
- exact mean latency and speedup
- why rejected branches were rejected

**Step 2: Verify wording stays bounded**

Run:
```bash
rg -n "10%|speedup|rejected|baseline" \
  /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-set-cache-scheduler.md \
  /home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-cache-aware-resident-scheduler-loop.md
```

**Step 3: Commit**

```bash
git add /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-resident-set-cache-scheduler.md /home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-18-cache-aware-resident-scheduler-loop.md
git commit -m "docs: record retained scheduler search outcomes"
```
