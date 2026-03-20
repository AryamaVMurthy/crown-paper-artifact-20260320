# FastVLM and Gemma1B Cache Sweep plus Smart Preload Design

## Goal

Extend the existing Gemma270 cache-state optimization methodology to `FastVLM-0.5B` and `Gemma3-1B-IT`, then measure the full end-to-end effect of explicit cache state and smart warm-cache preload on the retained SM8750 workloads.

## Why this slice matters

The current repo already has:
- direct three-state cache sweeps for `gemma270.cpu` and `gemma270.npu`
- warm-state and reset-state studies for `FastVLM`
- warm-state studies for the voice pipeline
- hardware-profile sweeps that already consume cache-state priors for `fastvlm`, `gemma270`, and `gemma1b`

What is missing is a unified, direct, model-level cache experiment surface for:
- `fastvlm.cpu`
- `fastvlm.npu`
- `gemma1b.cpu`
- `gemma1b.npu`

and a distinct preload surface that can answer:
- how much of the gain comes from runtime cache reuse alone
- how much comes from intentional warm loading before the first user request
- whether the effect survives full end-to-end workloads and scheduler evaluation

## Scope

This slice has two linked parts.

### 1. Direct measured cache sweeps

For each support-safe retained backend lane:
- `nocache`
- `cold_cache`
- `warm_cache`

Target lanes:
- `gemma270.cpu`
- `gemma270.npu`
- `fastvlm.cpu`
- `fastvlm.npu`
- `gemma1b.cpu`
- `gemma1b.npu`

Each sweep must:
- fail fast if expected cache-build or cache-load markers are absent
- emit JSON, Markdown, and HTML reports
- record latency, pass/fail, semantic validity, logs, and available power metrics

### 2. Smart warm-cache preload

Add an explicit preload surface that warms selected models before request handling starts.

Required properties:
- preload is explicit and user-visible
- preload can be toggled on or off
- preload failure is explicit, never silent
- preload can be combined with the direct cache-state studies and end-to-end workload studies

The preload slice must measure:
- first request latency without preload
- first request latency after preload
- warm steady-state follow-up latency
- time spent in preload itself

## Recommended architecture

### Reuse the Gemma270 cache-sweep contract

The current scripts
- `scripts/run_live_device_gemma270_cpu_cache_sweep.py`
- `scripts/run_live_device_gemma270_npu_cache_sweep.py`

already encode the right experiment contract:
- explicit state naming
- deterministic cache-dir reset
- `disable_cache=True` for `nocache`
- build-marker enforcement for `cold_cache`
- load-marker enforcement for `warm_cache`
- uniform summary/report emission

The new FastVLM and Gemma1B runners should reuse this pattern instead of inventing a separate cache-study format.

### Separate cache-state from preload

Cache-state and preload are related but not identical.

Cache-state answers:
- what the runtime does when a cache directory is absent or present

Preload answers:
- whether the system should proactively pay a warm-up cost before the first user request

They should be measured as separate control variables so the paper can report both:
- direct cache reuse benefit
- preload benefit on startup and first-use latency

### Keep support truth explicit

All retained backend constraints remain active:
- unsupported GPU paths stay unsupported
- hybrid NPU lanes are treated as hybrid, not “fully NPU”
- any unstable or failing cache lane becomes negative evidence, not a hidden omission

## Experiment matrix

### Model-level cache studies

For each of six lanes:
- `nocache`
- `cold_cache`
- `warm_cache`

### Model-level preload studies

For each retained lane that survives the cache sweep:
- `preload_off + first_request`
- `preload_on + first_request`
- `preload_on + warm_followup`

### End-to-end workload studies

For retained workloads:
- `vlm_one_shot`
- `voice_assistant`
- `multimodal_rag`

Run each under:
- current behavior
- cache-oblivious mode or explicit `nocache` where possible
- measured warm-cache-aware mode
- smart preload off
- smart preload on

### Scheduler studies

Re-run scheduler comparisons with:
- current cache priors
- refreshed measured cache priors from new sweeps
- preload disabled
- preload enabled for relevant warmed models

## Metrics

### Primary

- end-to-end latency
- TTFT / first output latency where available
- p50 and p95 latency
- pass rate
- semantic pass rate
- speedup versus baseline

### Secondary

- cache build detected
- cache load detected
- preload duration
- energy / mean power when available
- scheduler regret changes after cache-prior refresh

## Expected outcomes

### Likely positive

- `gemma1b.cpu` should show measurable cache benefit similar in shape to `gemma270.cpu`
- `fastvlm` may show meaningful startup or first-request improvement if its LiteRT path reuses cache artifacts consistently
- smart preload should improve first-user-request latency even if steady-state latency remains unchanged

### Likely flat or small

- `gemma1b.npu` hybrid helper-cache effect may be small, similar to `gemma270.npu`
- `fastvlm` steady-state warm benefit may remain modest or path-specific, consistent with the current warm-state study

### Possible negative evidence

- some FastVLM lanes may not expose strong cache-load markers or may remain unstable under hard resets
- preload may help only cold start, not later requests

These outcomes are still useful and should remain explicit.

## Risks

### FastVLM cache observability gap

The current FastVLM warm-state study measures cold versus warm behavior but does not yet prove the same cache-build and cache-load semantics as the Gemma270 cache sweeps. If those markers are unavailable, the first subtask is to add truthful cache observability rather than faking parity.

### Gemma1B runner gap

The repo currently exposes `gemma1b` in measured backend matrices and hardware-profile sweeps, but a direct dedicated cache-sweep runner is not yet visible. That runner must be added before any claim is made.

### Preload contamination

Preload experiments can easily contaminate subsequent “cold” runs if teardown is incomplete. Every preload benchmark must include an explicit reset path and a verifiable cache state before timing starts.

## Success criteria

This slice is complete when:
- dedicated FastVLM cache sweep runners exist and are verified
- dedicated Gemma1B cache sweep runners exist and are verified
- preload can be toggled deterministically
- with/without preload experiments are available for retained workloads
- refreshed reports include exact baseline and speedup tables
- scheduler/profile ingestion can consume the new measured cache results
- all negative or unsupported outcomes remain visible in the final reports
