# CASES Main Execution Brief

This is the canonical paper-facing execution brief for the `SM8750 / QIDK` edge-AI project.

Primary project claim:

**A support-aware, cache-aware, hardware-calibrated scheduler for heterogeneous multimodal edge pipelines on SM8750 can outperform static policies by jointly choosing backend placement, discrete model variants, and warm/cold runtime state while preserving bounded task quality.**

Everything in this project should strengthen that claim.

## 1. Main Directions

### Direction 1: Close the live online scheduler story

This is the highest-priority direction.

The paper gets substantially stronger when the scheduler is making real live-device decisions, those decisions are executed, and the results are logged and validated against strong baselines.

Focus on:
- whether the scheduler’s chosen plan is actually better than fixed alternatives on device
- whether predicted ranking matches actual ranking
- whether support-aware filtering changes outcomes
- whether the scheduler remains stable over repeated runs and request streams

### Direction 2: Make cache state a first-class runtime variable

Cache state is now one of the strongest hardware/runtime contributions in the project.

Focus on:
- cold start vs cold cache vs warm cache vs steady state
- which stages benefit from warmness
- whether preserving warmth changes the best plan over a stream
- whether hybrid NPU helper-cache propagation produces measurable gains

### Direction 3: Identify the few knobs that truly move the system

Do not optimize every knob equally.

Focus on:
- first-order movers: cache state, CPU threads, VTCM, visual token budget, output length, chunk size, top-k
- weak movers: flat or unstable knobs
- interaction effects: isolated winners that do not stay winners when combined

### Direction 4: Tighten the simulator into a ranking-quality engine

The simulator does not need to be physically perfect. It needs to rank plans well enough to drive useful scheduling.

Focus on:
- top-1 and top-3 recall
- regret vs oracle
- whether cache/transfer/memory state improves ranking
- where ranking error is concentrated

## 2. What To Optimize For

Optimize for:
- end-to-end latency
- p95 latency
- cold-start latency
- warm-start latency
- peak memory
- runtime stability
- bounded quality
- simulator ranking quality
- stream-level performance

Do not optimize for:
- single-stage microbenchmark speed alone
- raw throughput if quality or stability breaks
- knobs that win in one run but fail holdout

## 3. Experiment Families

### A. Stage characterization

Measure:
- total latency
- initialization cost
- steady-state latency
- warm vs cold behavior
- output validity
- peak-memory proxy
- cache markers where valid

Run across retained lanes:
- FastVLM CPU and NPU
- Gemma270 CPU and hybrid NPU
- Gemma1B CPU and hybrid NPU
- EmbeddingGemma CPU and GPU
- Whisper CPU and hybrid NPU

### B. Knob-surface experiments

FastVLM:
- visual token budget
- image size / fidelity
- TTFT and prefill behavior
- semantic quality floors

Gemma:
- max output tokens
- greedy vs beam
- beam width if stable
- exact-output behavior
- decode slope
- memory / KV growth

Whisper:
- chunk size
- overlap
- transcript correctness
- streaming lag

Retrieval:
- top-k
- rerank depth
- wall time
- downstream answer quality
- CPU vs GPU behavior

### C. Cache-state experiments

Measure wherever structurally valid:
- `nocache`
- `cold_cache`
- `warm_cache`

Apply to:
- Gemma270 CPU
- Gemma270 hybrid NPU helper path
- Gemma1B CPU and hybrid helper path if valid
- retained CPU/XNNPACK paths with explicit cache logs
- compiled/warm residency state where relevant

### D. Transfer and handoff experiments

Measure real stage-boundary cost:
- FastVLM → Gemma
- Whisper → Gemma
- Retrieval → Gemma
- ingress copy vs low-copy path where available
- cases where a locally faster stage makes end-to-end slower

### E. Full-pipeline plan evaluation

For each retained workload:
- enumerate feasible discrete plans
- evaluate enough of them on device for a fixed request set
- compare simulator ranking to actual best plan
- compute the oracle best feasible plan from measured results

### F. Online scheduler experiments

Run live scheduler on device for:
- `vlm_one_shot`
- `voice_assistant`
- `multimodal_rag`

Log:
- selected plan
- predicted latency
- actual latency
- chosen knobs
- rejected candidates
- quality result
- memory proxy
- cache state

### G. Stream and repeated-holdout experiments

Use mixed request streams such as:
- image → voice → image → rag → image
- repeated VLM requests with mixed cache state
- alternating short and long Gemma requests
- mixed stream with retrieval bursts

## 4. Baselines

Static:
- quality-first
- latency-first
- balanced

Single-factor:
- placement-only
- knob-only
- cache-oblivious
- support-oblivious
- memory-oblivious
- transfer-oblivious

Backend-restricted:
- CPU-only where feasible
- NPU-centric where feasible
- retrieval CPU-only vs GPU

Oracle:
- best feasible plan on fixed measured offline sets

## 5. Ablations

Remove one component at a time:
- no simulator
- no support-awareness
- no cache-awareness
- no transfer model
- no memory/KV model
- no phase-aware control

Knob-family ablations:
- visual-only
- decode-only
- retrieval-only
- cache-only
- placement-only

Cache-specific:
- cache-oblivious
- cache-aware without residency logic
- cache-aware with warm-preservation logic

Interaction:
- best single knob
- pairwise combinations
- full chosen combination

## 6. Fields To Optimize

Runtime / backend:
- backend placement
- support-safe path selection
- warm/cold execution state
- compiled-variant selection
- residency and reuse

Memory:
- peak memory
- model residency
- cache-state preservation
- KV growth
- working-set pressure

Transfer / data movement:
- stage handoff cost
- low-copy ingress if available
- cross-backend tensor movement
- retrieval result packaging

Quality / control:
- bounded quality under aggressive settings
- decision stability
- exact-output behavior where needed
- task-specific floors

Cache / state:
- warm-start reuse
- cache retention
- helper-subgraph cache reuse
- cold-start penalties
- repeated-request behavior

## 7. Rigour Rules

- predefine success criteria before each experiment
- separate cold, cold-cache, warm-cache, and steady-state behavior
- keep support truth explicit
- preserve negative results
- use fixed calibration, validation, and holdout sets
- log decisions, not just outputs
- report p50, p95, min/max or spread, and repeated-run stability
- keep all claims bounded to measured evidence

## 8. Main Execution Sequence

### Phase 1
- tighten stage-level calibration
- ensure all retained lanes have solid latency, memory, and cache-state profiles

### Phase 2
- refine the simulator for latency, transfer, cache state, memory/KV pressure, and quality proxy

### Phase 3
- enumerate feasible plan sets and measure enough on device to validate ranking quality

### Phase 4
- run main scheduler-vs-static live-device experiments

### Phase 5
- run ablations to show why the system works

### Phase 6
- run repeated holdout and mixed-stream experiments to show stability and warm-state effects

### Phase 7
- cut scope aggressively and keep only the knobs and directions with clean measured value

## 9. What To Cut

Cut or de-emphasize:
- knobs with negligible gains
- broad agentic framing not tied to scheduling
- isolated micro-optimizations with no end-to-end impact
- anything that weakens the central paper claim

## 10. Final Paper Must Show

1. The hardware/runtime stack is imperfect and support-constrained, but real.
2. Cold/warm cache state and backend support materially affect which plan is actually best.
3. A calibrated simulator ranks plans well enough to drive useful scheduling.
4. The full scheduler beats strong static baselines on real workloads while preserving bounded quality.
5. A small set of knobs and interaction effects matter a lot, while many others do not.

## 11. Continuation Loop Prompt

For each iteration of the research loop, output exactly:
1. the single biggest paper weakness right now
2. the single most valuable next experiment or analysis
3. the single most valuable next optimization direction
4. one thing that should be explicitly cut, de-prioritized, or rejected
5. one updated, tighter paper statement if the current one is too broad

Prioritize:
- live-device scheduler vs static baselines
- cache-aware vs cache-oblivious scheduling
- support-aware vs support-oblivious scheduling
- simulator ranking accuracy and regret
- mixed-stream warm/cold behavior
- repeated holdout with scheduler active
