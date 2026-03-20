# Heterogeneous Cache-Aware Scheduler Paper Strengthening Design

## Goal

Strengthen the current SM8750 paper around its best-supported claim:

> A support-aware, cache-aware, hardware-calibrated scheduler for heterogeneous multimodal edge pipelines can outperform strong static policies by choosing backend placement, bounded model variants, and runtime state while preserving support truth and bounded quality.

The design keeps the paper centered on three things:
- heterogeneous CPU/NPU system behavior
- cache and runtime state as first-class scheduler variables
- measured live scheduling value rather than isolated accelerator wins

## Why this redesign is needed

The current manuscript already has several strong artifact-backed wins:
- live bounded-suite scheduler closure with zero regret on retained workloads
- hybrid voice win over static CPU
- FastVLM budget win
- Gemma1B CPU cache and thread wins
- Gemma1B CPU cache-resident service-window speedup up to `16.05x` preload-inclusive

What is still underdeveloped is the heterogeneous systems story. Right now the paper contains good measurements, but the strongest new contribution is not yet framed tightly enough as:
- when NPU or hybrid NPU actually wins
- when cache state changes the decision
- when a resident window should be preserved
- how handoff and helper-stage cost affect end-to-end heterogeneous plans

The paper should therefore be tightened around heterogeneous scheduling, cache/state, and support-aware runtime decisions, while removing benchmark-dump material and low-yield microknob clutter.

## Paper center of gravity

The final paper should be built around this argument:

1. **Support awareness is a correctness mechanism**
- infeasible manifests must be filtered before ranking
- support-oblivious scheduling fails in live execution

2. **Cache/state awareness is a temporal scheduling mechanism**
- cold start, cold cache, warm cache, and true reset lead to different best actions
- preserving the right resident state can dominate end-to-end behavior

3. **Heterogeneous CPU/NPU scheduling works only inside measured win regions**
- hybrid or NPU lanes are not universally better
- the scheduler must understand support truth, state, and handoff cost

4. **The strongest retained system win comes from resident-state preservation**
- not from unsupported overlap claims
- not from flat hardware microknobs
- not from synthetic accelerator-only throughput framing

## Research questions

### RQ1. Heterogeneous win regions
Under what measured conditions is CPU, hybrid NPU, or NPU the best retained choice?

### RQ2. Runtime state sensitivity
Which runtime state variables change the winning plan enough to justify planner-visible modeling?

### RQ3. Residency and reuse
When should the scheduler preserve a resident warm window instead of paying repeated cold-start or cold-cache costs?

### RQ4. Handoff-aware heterogeneity
How much of the end-to-end result comes from compute placement versus transfer, helper-stage, setup, or handoff cost?

## Proposed research program

### 1. Heterogeneous win-region study

Build measured win-region maps across retained workloads and support-safe manifests.

Primary axes:
- workload family
- backend family: CPU, hybrid NPU, NPU where retained
- state regime: cold start, cold cache, warm cache, true reset
- reuse distance
- request burst length
- prompt/output length where applicable

Primary outputs:
- backend win-region heatmaps
- state-conditioned best-backend tables
- scheduler rules justified by measured regions

### 2. Stage-ownership and handoff-cost study

For the strongest heterogeneous workloads, decompose end-to-end latency into:
- stage compute
- runtime setup
- helper CPU cost
- backend handoff / transfer cost
- cache benefit

Primary workloads:
- `voice_assistant`
- `multimodal_rag`

Primary outputs:
- stage-ownership ablation table
- stacked handoff-cost figures
- explanation of why hybrid wins or loses

### 3. Reuse-aware resident-window scheduler

Extend the scheduler with a bounded resident-window policy:
- preserve warm Gemma CPU service only when short-horizon reuse justifies it
- avoid serialized preload policies that are already known to regress
- treat resident-window creation as an explicit action with measurable cost

Primary outputs:
- ablation against FIFO, support-aware only, cache-aware only, always-warm, and offline oracle
- warm-hit rate versus latency plots
- reuse-distance sensitivity

### 4. Reset and thermal robustness study

Repeat main retained policies under:
- cold boot
- cold cache
- warm cache
- true reset
- long service window / thermal drift

Primary outputs:
- request-index latency curves
- p50/p95/stability tables
- state-regime robustness comparison

### 5. NPU contention and VTCM-aware scheduling

Measure heterogeneous interference when multiple NPU-eligible requests compete.

Primary axes:
- interleaved voice/VLM/RAG streams
- NPU contention on retained safe lanes
- VTCM budget conditions

Primary outputs:
- contention-aware vs oblivious scheduler ablation
- VTCM-aware selection results
- measured NPU saturation or flatness boundaries

## Data inclusion policy

The paper must not include the following in primary figures or headline tables:
- incomplete runs
- unsupported lanes
- `NaN`, null, zeroed placeholder, or degenerate rows
- failed or unstable lanes presented as positive evidence
- one-off probes that did not survive repeated-run confirmation

Primary paper data must satisfy all of:
- support-safe
- complete
- non-degenerate
- directly relevant to the heterogeneous/cache/scheduling claim
- repeated or otherwise stable enough to retain

What remains allowed:
- weak or negative results in bounded discussion/limitations text
- explicit failure evidence where it strengthens support-awareness claims

## Paper cleanup strategy

### Remove or demote
- low-yield benchmark inventory dumps
- flat microknob results from primary sections
- generic accelerator framing not tied to scheduling
- unsupported or incomplete lane visuals
- weak persistent-service or serialized-preload experiments from main results

### Keep and emphasize
- live scheduler versus strong static baselines
- support-oblivious failure evidence
- heterogeneous stage-ownership results
- cache-state win regions
- resident-window scheduling results
- repeated holdout and true-reset robustness
- only the few hardware/runtime knobs that materially move the system

## Proposed final paper structure

1. Introduction
- narrow the claim to heterogeneous scheduling with support truth and runtime state

2. System
- candidate manifests
- support filter
- runtime-state model
- heterogeneous stage ownership
- resident-window scheduler

3. Methodology
- retained workloads
- support-safe candidate sets
- state regimes
- repeated-run protocol
- paper data exclusion policy

4. Main results
- live scheduler vs static baselines
- heterogeneous win-region results
- cache-state and resident-window results
- stage-ownership and handoff decomposition

5. Robustness
- true reset
- repeated holdout
- thermal drift
- contention/VTCM where retained

6. Discussion
- what actually drives gains
- where NPU helps
- where NPU does not help
- what the scheduler should ignore

7. Limitations
- concise, explicit, truthful

## Figures to add

- backend win-region heatmap
- reuse distance vs speedup
- request index vs latency in long windows
- handoff-cost decomposition bars
- policy regret distributions
- resident-set or resident-window decision map
- contention/VTCM scheduler ablation figure

## Tables to add

- retained primary results table
- heterogeneous stage-ownership ablation
- state-regime robustness table
- simulator error decomposition table
- contention/VTCM-aware scheduling comparison

## Success criteria

This research-strengthening program is successful when:
- the paper’s main story is unmistakably heterogeneous/cache/scheduling
- primary figures contain only retained, non-degenerate, support-safe data
- NPU/hybrid use is framed by measured win regions instead of generic accelerator claims
- resident-window scheduling is evaluated as a first-class mechanism
- handoff/transfer costs are visible enough to explain heterogeneous outcomes
- the final paper is stronger because of clearer systems insight, not because of more plots alone
