# Bounded Cache Scheduler Search Design

**Date:** March 18, 2026

**Objective**

Find 1-2 scheduler configurations that deliver a real, repeated live-device speedup over the strongest relevant baseline, with a primary target of `>= 10%` stream-level latency improvement and a hard requirement that any retained win survive fair isolated comparison.

**Problem**

Recent resident/preload policy experiments produced small apparent wins that collapsed once the comparison harness was corrected for policy-order contamination. The artifact now has a correct cache-aware scheduler and fairer evaluation infrastructure, but not yet a new scheduler headline. The next step is not ad hoc tuning. It is a bounded search over scheduler-relevant combinations that are already measurable in the codebase: cache-awareness, warm-state handling, calibrated thread/VTCM knobs, manifest families, and short-horizon reuse scoring.

**Non-Goals**

- Do not chase simulator-only wins.
- Do not keep results below the keep threshold just because they are positive.
- Do not broaden the paper into generic parallel systems optimization.
- Do not claim overlap-based wins unless overlap actually executes end to end on device.
- Do not use any hardcoded speedup constants or intuition-driven defaults.

**Search Principle**

Only search combinations that satisfy all of the following:

1. The mechanism exists in the current executor or can be added without inventing unsupported runtime behavior.
2. Its benefit can be calibrated from checked-in curves or new bounded sweeps.
3. It can be compared fairly with the rotating isolated holdout harness.
4. It fits the paper’s core story: cache-aware, warm-aware, hardware-calibrated scheduling.

**Bounded Search Axes**

1. Manifest-selection family
   - support-aware cache-aware scheduler
   - support-aware cache-oblivious scheduler
   - fixed static isolated-best baseline
   - placement-only variant
   - knob-only variant

2. Warm/cache-state policy
   - no warm tracking
   - tracked warm state only
   - tracked warm state + runtime reset awareness
   - tracked warm state + reuse-density scoring
   - tracked warm state + preserve/evict scoring

3. Tunable first-order knobs
   - CPU thread count
   - CPU cache use / cache-dir preservation
   - NPU VTCM size
   - FastVLM visual token budget

4. Bundle / preload policy
   - disabled
   - explicit preload only if actual executed preloads occur and pass fair live comparison
   - reject if the policy win does not come from a real executed mechanism

5. Stream family
   - mixed default
   - mixed cache pressure
   - rag repeat hot
   - voice repeat hot
   - reset-heavy families only after the non-reset search is exhausted

**Primary Hypothesis Ordering**

1. Mixed-stream cache-aware manifest selection plus sparse calibrated knobs
   - Most likely place to find a real scheduler win.
   - Historical evidence already suggests heterogeneous manifest choice matters here.

2. Mixed-stream reuse-density scoring
   - Only if mixed-stream baseline still leaves repeated warm reuse unused.

3. RAG hot-repeat cache-aware tuning
   - A plausible secondary stream if mixed default does not yield `>=10%`.

4. Voice-only warm policies
   - Keep only if a real executed mechanism produces a stable gain.
   - Current evidence suggests this family is weak.

5. VLM hot/reset families
   - Only after FastVLM path stability and fairness are clean.

**Required Baselines**

Every candidate must be compared against:

- `static_isolated_best`
- `scheduler_support_cache_oblivious`
- the current bounded `scheduler_support_cache_aware`

If a candidate does not beat the strongest of these on repeated fair live runs, it is not a paper-positive result.

**Fairness Rule**

All retained comparisons must use isolated policy runs with rotated policy order across repeats. Sequential multi-policy runs on a shared live runtime are permitted for diagnosis only, not for retained claims.

**Promotion Thresholds**

Main-paper threshold:

- `>= 1.10x` mean speedup vs strongest baseline
- pass rate no worse than baseline
- repeated fair holdout
- stable or explainable decision pattern

Secondary threshold:

- `1.02x` to `<1.10x` may be kept only if it directly supports the core cache-aware scheduler story and is much more stable than alternatives

Reject if:

- `< 1.02x`
- mechanism never actually executes
- result is order-sensitive
- result appears only on one run
- pass rate degrades

**Experiment Sequence**

1. Finish the fair voice baseline run already in progress.
2. Run the same fair rotated isolated harness on `mixed_default` with:
   - cache-aware
   - cache-oblivious
   - static isolated best
3. If mixed default shows a real gap, expand that family with:
   - knob-only
   - placement-only
   - cache-aware + sparse knobs
4. If mixed default still falls short of `>=10%`, run `mixed_cache_pressure`.
5. If still below threshold, move to `rag_repeat_hot`.
6. Only then revisit voice-only or preload-style variants.

**Keepable Outcomes**

The search is successful if it yields either:

1. A `>=10%` fair live speedup on mixed or RAG streams from cache-aware manifest scheduling plus calibrated knobs, or
2. A smaller but stable cache-aware scheduler win that clearly survives fair comparison and strengthens the paper more than any preload/parallel variant

**Likely Paper Outcome**

The most likely good result is not “aggressive preloading” or “parallel everywhere.” It is a simpler and stronger message:

- the best scheduler win comes from cache-aware state-conditioned manifest choice plus a sparse set of calibrated high-leverage knobs
- not from broad microknob search or fragile preload orchestration
