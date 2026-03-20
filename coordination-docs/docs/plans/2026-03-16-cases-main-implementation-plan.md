# CASES Main Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Turn the `SM8750 / QIDK` project into a publishable CASES-style systems paper centered on a support-aware, cache-aware, hardware-calibrated scheduler that is validated with real live-device execution, strong baselines, and rigorous holdout evidence.

**Architecture:** Keep the work centered on one claim: the scheduler should use measured stage data, cache state, support constraints, and hardware profiles to choose real executable plans for multimodal pipelines on `SM8750`. Build the paper around live-device scheduler decisions, explicit cache-state reasoning, NPU-first execution where it matters, and CPU+NPU heterogeneous execution where it is support-safe and measured.

**Tech Stack:** LiteRT, LiteRT-LM, WhisperKit/Whisper, Qualcomm QNN/QAIRT, Android arm64, `adb`, Python experiment harnesses, Markdown/JSON/HTML reports, device-backed workload runners, simulator-backed scheduling.

---

### Task 1: Canonicalize the paper scope and operating rules

**Files:**
- Create: `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-16-cases-main-execution-brief.md`
- Create: `/home/aryamavmurthy/work/multiagent-heterogenous/AGENTS.md`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/knobpilot_foundation_status_20260316.md`

**Step 1: Freeze the central claim**

Write the canonical brief and make it the primary document for future work. Keep one central claim and make every experiment or optimization answer to it.

**Step 2: Tighten repo-local rules**

Create a concise repo-local `AGENTS.md` that emphasizes:
- no silent fallback
- bounded evidence-backed claims
- cache-aware and support-aware scheduling
- NPU-first optimization
- CPU+NPU heterogeneous execution where explicit and measurable

**Step 3: Verify the operating docs exist**

Run:
```bash
test -f docs/plans/2026-03-16-cases-main-execution-brief.md
test -f AGENTS.md
```

Expected: both files exist and the local `AGENTS.md` stays under the requested size budget.

### Task 2: Lock the retained live-device workload set and baselines

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/device_workloads.py`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/knobpilot_end_to_end_live_20260316/live_device/report.json`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.json`

**Step 1: Freeze the retained workloads**

Use the current three retained workloads as the paper core:
- `vlm_one_shot`
- `voice_assistant`
- `multimodal_rag`

**Step 2: Freeze strong static baselines**

For each workload, define and check in:
- quality-first static
- latency-first static
- balanced static
- placement-only
- knob-only
- cache-oblivious
- support-oblivious

**Step 3: Verify baseline coverage**

Add a machine-readable baseline manifest table and verify every retained workload has every required baseline before running scheduler comparisons.

### Task 3: Tighten stage characterization into paper-grade calibration data

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/ingest.py`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/stage/registry.py`
- Reference reports under:
  - `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Ensure retained stages have calibration rows**

For every retained stage/backend lane, ensure the calibration bundle includes:
- latency
- warm/cold state where valid
- memory proxy
- quality proxy
- explicit support state

**Step 2: Add missing cache-state rows**

Extend characterization to any retained CPU/XNNPACK lane that can emit explicit cache markers, including:
- Gemma270 CPU
- Gemma1B CPU if valid
- hybrid helper-cache paths where valid

**Step 3: Verify stage completeness**

Add a completeness check that fails if a retained stage is referenced by the scheduler but lacks measured or explicitly documented calibration evidence.

### Task 4: Make cache state first-class in the scheduler

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/eval/hardware_profile_sweep.py`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/simulator/model.py`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/planner.py`

**Step 1: Separate cold and warm state explicitly**

Represent:
- cold start
- cold cache
- warm cache
- warm resident state

as independent scheduler-visible state, not as a hidden adjustment.

**Step 2: Preserve cache evidence by stage**

Use measured cache-state reports to score stage candidates differently depending on state. Keep CPU warm-cache and hybrid NPU helper-cache distinct because their effect sizes are different.

**Step 3: Add cache-aware baselines**

Compare:
- cache-oblivious scheduling
- cache-aware scheduling without warm-preservation logic
- cache-aware scheduling with warm-preservation logic

**Step 4: Verify cache-aware ranking**

Produce a report that shows when cache-aware planning changes the chosen plan and whether the actual measured outcome improves.

### Task 5: Prioritize the knobs that actually matter

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma270_cpu_thread_sweep_20260316/report.json`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma270_cpu_cache_sweep_20260316/report.json`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma270_npu_vtcm_sweep_20260316/report.json`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/report.json`

**Step 1: Promote first-order knobs**

Keep these as first-class scheduler knobs if they continue to show real movement:
- visual token budget
- max output tokens
- chunk size / overlap
- CPU thread count
- cache state
- VTCM size
- retrieval top-k and rerank depth

**Step 2: De-prioritize weak knobs**

Demote or cut knobs that are flat in measured evidence, such as:
- HVX thread count if it stays effectively flat
- graph priority for isolated single-model latency
- any other knob with negligible end-to-end effect

**Step 3: Require interaction studies**

Do not assume single-knob winners stack. For any promoted knob family, run bounded pairwise or structured interaction sweeps before elevating it into the default scheduler policy.

### Task 6: Strengthen the simulator for ranking, not physics

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/simulator/model.py`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/simulator/verification.py`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/knobpilot_measured_bundle_20260316/simulator_verification.json`

**Step 1: Optimize for ranking quality**

Track:
- top-1 recall
- top-3 recall
- regret vs oracle
- where ranking errors cluster

**Step 2: Add the missing state variables where they help ranking**

Strengthen the model with:
- cache state
- transfer cost
- memory/KV pressure
- support feasibility
- thermal/runtime state

only where they improve ranking or regret.

**Step 3: Verify with fixed splits**

Use explicit calibration, validation, and holdout request sets. Do not silently change sets after seeing results.

### Task 7: Build a real live-device scheduler evaluation loop

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_knobpilot_end_to_end.py`
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/executor/device_workloads.py`

**Step 1: Run the scheduler against fixed baselines**

For each retained workload, run:
- scheduler-selected plan
- quality-first baseline
- latency-first baseline
- balanced baseline
- placement-only baseline
- knob-only baseline

on the same request slices and device state assumptions.

**Step 2: Record scheduler decision trace**

Per request, log:
- feasible candidates
- rejected candidates and reasons
- chosen plan
- predicted latency
- actual latency
- quality result
- memory proxy
- cache state

**Step 3: Verify plan ranking against oracle**

For small fixed offline sets, measure enough feasible plans on the device to compute the oracle best plan and report scheduler regret.

### Task 8: Push NPU-first and CPU+NPU heterogeneous execution where it matters

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`
- Reference runtime workspace under:
  - `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/third_party/litert-lm/`

**Step 1: Keep the NPU-heavy plan surface explicit**

Prioritize NPU on:
- FastVLM core path
- Gemma hybrid transformer path
- Whisper encoder/decoder path where valid

**Step 2: Use heterogeneous CPU+NPU execution intentionally**

Treat CPU helper stages as explicit design choices, not accidents. Measure:
- helper-cache reuse
- handoff cost
- warm-preservation value
- whether keeping helper stages warm changes stream-level p95

**Step 3: Re-open overlap only when architecture supports it**

Investigate CPU+NPU overlap only with:
- separate executors or queues
- explicit state ownership
- explicit transfer/KV contracts

If the runtime still blocks overlap structurally, record that as a truthful negative result.

### Task 9: Run mixed-stream and repeated-holdout experiments

**Files:**
- Reference: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.json`

**Step 1: Add mixed request streams**

Run sequences like:
- image → voice → image → rag → image
- repeated VLM with changing cache state
- alternating short and long Gemma requests
- retrieval bursts

**Step 2: Measure stream-level behavior**

Report:
- p50 and p95
- warm-state reuse value
- decision stability
- quality stability
- whether the scheduler preserves the right warm stages

**Step 3: Keep holdout strict**

Use fixed holdout request sets and repeat counts. No informal “best looking” subsets.

### Task 10: Produce publishable ablation and paper artifacts

**Files:**
- Update: `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/2026-03-16-cases-main-execution-brief.md`
- Update: `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md`

**Step 1: Run the mandatory ablations**

Run and report:
- no simulator
- no support-awareness
- no cache-awareness
- no transfer model
- no memory/KV model
- no phase-aware control

**Step 2: Run cache-specific ablations**

Compare:
- cache-oblivious
- cache-aware without warm-preservation
- cache-aware with warm-preservation

in isolated-query and mixed-stream settings.

**Step 3: Cut aggressively**

Remove or de-emphasize:
- flat knobs
- low-yield micro-optimizations
- anything that does not strengthen the central scheduler claim

### Task 11: Verification and completion gate

**Files:**
- Update status/report surfaces in:
  - `/home/aryamavmurthy/work/multiagent-heterogenous/docs/plans/`
  - `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/`

**Step 1: Verify every new report**

Freshly run the exact commands that back new status claims.

**Step 2: Verify every paper-facing claim**

For each claim, ensure there is:
- a measured artifact
- exact metric values
- clear baseline
- bounded statement

**Step 3: Keep the repo clean**

Remove transient Python cache artifacts and any stale outputs that are no longer canonical.

**Step 4: Re-state the final bounded claim**

The final paper should show:
- support-constrained but real heterogeneous execution
- cache state materially affecting plan choice
- simulator ranking good enough to drive useful scheduling
- scheduler beating strong static baselines on real workloads while preserving bounded quality
- a small set of knobs and interactions mattering much more than the rest
