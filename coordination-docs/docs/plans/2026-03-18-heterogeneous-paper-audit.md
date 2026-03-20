# Heterogeneous Cache Scheduler Paper Audit

Date: `2026-03-18`

## Goal

Audit the current experiment surface against the intended paper claim:

> The paper should be centered on heterogeneous CPU/NPU scheduling, cache/runtime state, and support-aware planning on SM8750.

This audit identifies:
- what prior stages already complement that claim well
- what is usable only as bounded secondary evidence
- what is currently missing and should be built next

## What already complements the paper well

### 1. Live scheduler versus bounded strong baselines

Retained and strong:
- bounded live scheduler suites close with `0` regret on retained workloads
- `voice_assistant` hybrid path is a clear heterogeneous systems win
- `multimodal_rag` has a support-safe mixed CPU/NPU/GPU candidate comparison

Why this is paper-grade:
- directly tied to scheduler behavior
- support-safe
- live measured
- already framed as end-to-end heterogeneous decisions

### 2. Cache-state experiments on retained lanes

Retained and strong:
- `gemma1b.cpu` cache sweep
- `gemma270.cpu` cache sweep
- `fastvlm.cpu` cache sweep
- `gemma1b.npu` cache sweep as bounded secondary evidence

Why this is paper-grade:
- shows runtime state matters
- directly supports cache-aware scheduling
- strongest wins are concentrated in a few clearly interpretable levers

### 3. Gemma1B CPU resident-window service results

Retained and very strong:
- `Gemma1B CPU` cache-resident service window
- preload-inclusive speedup reaches `16.05x` over `nocache` at `64` requests

Why this is paper-grade:
- strongest end-to-end cache/state result in the repo
- directly motivates a reuse-aware or resident-window scheduler
- clearly belongs to the paper’s cache-aware systems story

### 4. Repeated stream and true-reset scheduler evidence

Retained and useful:
- support-oblivious failure
- cache-aware stream family wins
- repeated true-reset holdout robustness

Why this is paper-grade:
- demonstrates support awareness as correctness
- demonstrates runtime state as scheduler-visible
- gives robustness rather than only one-shot wins

### 5. FastVLM budget result

Retained and useful:
- visual token budget is a large and clean VLM-side lever

Why this complements the paper:
- it is a discrete scheduler-visible knob
- it interacts naturally with heterogeneous plan selection
- it is one of the few non-cache controls that really matters

## What is usable only as secondary evidence

### 1. Gemma1B NPU VTCM

Useful but secondary:
- real win (`1.285x`)
- good hardware/software co-design signal
- not strong enough to carry the paper by itself

### 2. Smart preload first-request improvements

Useful but bounded:
- helps cold-start
- does not create a strong steady-state throughput story

### 3. Hardware-profile sweeps

Useful as modeled support:
- good for planner reasoning and what-if analysis
- should not dominate the main results section unless paired with live retained closure

## What should not be primary paper evidence

### 1. Unsupported or incomplete lanes

Do not use in main figures/tables:
- unsupported combinations
- unstable combinations
- incomplete runs
- rows with `NaN`, null, placeholder zeroes, or degenerate outputs

### 2. FastVLM NPU cache observability failure

Keep only as bounded negative evidence:
- useful to justify support/evidence discipline
- not a main-result win

### 3. Serialized preload and persistent-service failures

Keep only as bounded negative evidence:
- useful to show what did not survive
- not primary paper visuals

### 4. Flat microknobs

Examples:
- HVX microtuning where effect is essentially flat
- weak graph-priority style controls

These clutter the paper more than they strengthen it.

## What is currently missing

### 1. Clean heterogeneous stage-ownership evidence

Missing:
- a report that directly says which stage runs where
- a decomposition of compute/setup/handoff/transfer/helper cost

Current gap:
- the paper has good heterogeneous outcomes
- but not a clean ownership/handoff artifact that explains them

### 2. Heterogeneous win-region mapping

Missing:
- explicit map of when CPU, hybrid NPU, or NPU is best
- state-conditioned backend choice surface

Current gap:
- current evidence is distributed across separate reports
- not yet synthesized into scheduler-facing win regions

### 3. Reuse-aware resident-window scheduler evaluation

Missing:
- scheduler mechanism that decides when to open/preserve a warm service window

Current gap:
- the resident-window result exists as a measured optimization surface
- but not yet as a scheduler-level mechanism and ablation

### 4. Reset/thermal drift decomposition

Missing:
- clearer explanation of why some short-window wins flatten or regress over longer windows

### 5. NPU contention and VTCM-aware scheduling ablation

Missing:
- direct live evidence that contention-aware or VTCM-aware scheduling changes outcomes

## Immediate implementation priorities

1. Build a heterogeneous stage-ownership report builder from existing retained baseline reports.
2. Use that builder to convert voice and RAG baseline suites into paper-ready ownership/handoff evidence.
3. Add a retained evidence policy to the paper asset pipeline.
4. Implement reuse-aware resident-window scheduler logic and compare it against current ablations.

## Conclusion

The current repo already contains enough strong evidence to support a good paper on heterogeneous scheduling, cache/state, and support-awareness. The main weakness is not lack of experiments in general; it is lack of synthesis in the exact dimensions the paper needs most:
- heterogeneous stage ownership
- win-region clarity
- resident-window scheduling as a mechanism
- robustness under reset and drift

That is the right next implementation direction.
