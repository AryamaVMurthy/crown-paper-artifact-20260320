# 2026-03-18 Autoresearch Log

Date: `2026-03-18`

## Current paper gap analysis

Already convincing:

- support-aware filtering is a correctness requirement, not a convenience
- cache/state is planner-relevant and non-monotonic
- heterogeneous winners are workload-dependent
- a few first-order knobs dominate:
  - Gemma1B CPU cache
  - Gemma1B CPU threads
  - FastVLM visual-token budget
  - bounded NPU VTCM refinement

Weak before this loop:

- repeated reset-heavy VLM behavior was not strong enough to promote as a clean scheduler win
- the paper asserted that only a few knobs matter, but did not yet show that a compact controller could preserve the full-profile winners

## Ranked hypothesis queue

1. `H1`: a reset-aware state/risk estimator can reduce regret in repeated VLM true-reset streams
2. `H2`: a compact sparse controller over first-order cache/state knobs can preserve the full-profile winners with much lower search complexity
3. `H3`: a quality-guarded adaptive FastVLM budget controller can reduce latency without violating bounded quality
4. `H4`: a support-drift pipeline can detect silent-invalid cache configurations and strengthen scheduler correctness

## H1

Hypothesis:

- a reset-aware controller should lower regret on `vlm_reset_cold` while keeping pass rate unchanged

Why it fits:

- it directly targets the strongest open weakness in the paper's state-aware scheduler story

Design:

- baseline: retained March 16 `scheduler_support_cache_aware` result in `live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316`
- acceptance criteria:
  - lower mean regret than `382.9521 ms`
  - equal or better pass rate
  - stable repeated behavior

Experiment 1:

- single fresh live probe:
  - [single-policy probe](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_vlm_reset_cold_singlepolicy_probe_20260318/report.json)

Result:

- single-run regret improved to `92.3108 ms`
- policy selected CPU on the cold step and NPU on both reset steps

Experiment 2:

- repeated holdout:
  - [h1 repeat holdout](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/live_scheduler_streams_vlm_reset_cold_h1_repeat_20260318/holdout_report.json)

Result:

- `pass_rate = 2/3`
- one cold-step CPU run failed with `rc=134`
- in both passing runs, the reset-step oracle flipped back toward CPU
- repeated mean regret over passing runs rose to `996.70675 ms`

Decision:

- `REJECT`

Reason:

- the result is not stable enough for paper promotion
- it weakens, rather than strengthens, the paper's reset-aware scheduling story if presented as a win
- the correct paper use is as a bounded negative result: reset-heavy VLM remains unstable and should stay future work

## H2

Hypothesis:

- a sparse controller over first-order cache/state profile families preserves the useful hardware-profile winners while avoiding broad profile search

Why it fits:

- it sharpens the paper's existing claim that only a few controls matter
- it stays centered on cache/state-aware scheduling rather than generic optimization

Design:

- data:
  - measured-cache hardware profile sweep
  - measured-VTCM hardware profile sweep
  - measured-HTP hardware profile sweep
- sparse family set:
  - `measured_cpu_cache_warm`
  - `doc_modeled_cache_hot`
  - `measured_npu_vtcm_8mb`
- acceptance criteria:
  - preserve the exact winner in retained workload-by-scenario cells
  - materially reduce search families

Experiment:

- [sparse controller report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/sparse_controller_20260318/report.md)

Result:

- full profile family count: `21`
- sparse profile family count: `3`
- reduction ratio: `7.0x`
- retained cell count: `12`
- exact winner match count: `12/12`
- exact winner match rate: `1.0`

Decision:

- `ACCEPT`

Reason:

- strong match to the paper narrative
- easy to explain honestly
- based on retained device-grounded profile surfaces
- demonstrates that sparse state-conditioned control is sufficient while broad microknob exploration is unnecessary

## H3

Hypothesis:

- a quality-guarded adaptive FastVLM budget controller should improve latency while keeping bounded GQA quality loss acceptable

Why it fits:

- it extends an existing first-order knob without broadening the paper
- if it worked, it would turn the FastVLM budget result into a stronger scheduling contribution

Design:

- same-sample live GQA frontier on the retained first `50` canonical questions
- budgets compared: `96`, `160`, `256`
- acceptance criteria:
  - a higher budget must recover enough quality to justify adaptive escalation
  - the resulting rule must remain simple and robust

Experiment:

- retained baseline:
  - [FastVLM live GQA benchmark, 96 tokens](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/fastvlm_live_device_gqa_benchmark_20260316/report.md)
- fresh live reruns:
  - [FastVLM budget frontier report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/fastvlm_budget_frontier_20260318/report.md)

Result:

- budget `96`: accuracy `0.64`, mean latency `157.64 ms`
- budget `160`: accuracy `0.50`, mean latency `193.61 ms`
- budget `256`: accuracy `0.28`, mean latency `288.01 ms`
- versus the retained `96` run:
  - `160` fixed only `1` wrong answer but regressed `21` previously correct ones
  - `256` fixed `0` wrong answers and regressed `29` previously correct ones

Decision:

- `REJECT`

Reason:

- retained live evidence does not support adaptive escalation
- on the same sample set, higher budgets are both slower and less accurate
- the strongest honest paper statement is the opposite of the original hypothesis: `96` is the dominant retained operating point

## H4

Hypothesis:

- an automated support-drift pipeline can detect silent-invalid cache configurations that the runtime nominally accepts

Why it fits:

- it strengthens the existing support-truth and cache-evidence story
- it converts a one-off negative lane into a reusable correctness check

Design:

- synthesize all retained live cache sweeps
- classify each lane by observed cache evidence:
  - `observable_cache_supported`
  - `accepted_but_opaque`
  - `explicit_failure`
- acceptance criteria:
  - must detect at least one real silent-invalid lane
  - must stay tied to live-device cache evidence rather than simulator proxies

Experiment:

- [support drift report](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/support_drift_20260318/report.md)

Result:

- lane count: `6`
- observable cache-supported lanes: `5`
- accepted-but-opaque lanes: `1`
- headline case: `fastvlm_npu`
- `fastvlm_npu` accepted `cache_dir` in both cold and warm runs but emitted neither cache-build nor cache-load markers

Decision:

- `ACCEPT`

Reason:

- strong fit to the paper's correctness story
- directly catches a real silent-invalid configuration class
- easy to explain and grounded in retained live cache sweeps

## Keep for paper

- sparse first-order controller:
  - `3/21` profile families preserve `12/12` retained winners
- FastVLM same-sample budget frontier:
  - budget `96` dominates `160` and `256` on the retained 50-case live GQA slice
- support-drift pipeline:
  - `5/6` cache lanes are observable and one accepted-but-opaque lane (`fastvlm_npu`) is correctly rejected
- reset-heavy VLM remains explicitly bounded:
  - single-run improvements exist
  - repeated live behavior is unstable and not claim-worthy

## Rejected ideas

- promote reset-aware VLM switching as a paper win
  - rejected because repeated live behavior was unstable
- promote adaptive FastVLM escalation above `96`
  - rejected because same-sample live quality and latency both worsened at `160` and `256`
- broaden scheduler search with more HTP/HVX families
  - rejected because retained surfaces already show those families are flat relative to cache-first profiles
