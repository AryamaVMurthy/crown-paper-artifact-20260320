# Cache Sweep Design

Date: 2026-03-16

## Goal

Add a measured cache-hot versus cold-start study for the retained `gemma270` LiteRT-LM CPU and hybrid NPU lanes on the connected `SM8750`, and use the results to replace the current doc-modeled cache-hot hardware profile with a measured one when the data supports it.

## Why this slice

The prior hardware-level sweeps have already bounded the main exposed Qualcomm knobs on the retained single-model Gemma270 NPU lane:

- HTP mode matters and is already measured.
- VTCM matters and is already measured.
- HVX is effectively flat.
- graph priority is a negative result for isolated single-model latency.

Current upstream and local LiteRT/LiteRT-LM evidence both point to cache reuse as the next meaningful startup lever:

- LiteRT documents model initialization and first-inference latency as measurable performance surfaces.
- LiteRT runtime supports compilation caching.
- LiteRT-LM runtime already supports `cache_dir`, `:nocache`, weight-cache files, and program-cache files.
- Existing repo logs already show XNNPACK weight cache build and load events on successful CPU runs.

## Approaches considered

### Approach A: Measure only `--disable_cache=true|false`

Pros:
- smallest code change if the current CLI already exposes enough behavior

Cons:
- too coarse
- cannot force a dedicated cache directory
- makes it harder to separate:
  - cache-disabled
  - cold cache creation
  - warm cache reuse

### Approach B: Add an explicit `--cache_dir` surface and build a three-state sweep

Pros:
- directly matches the underlying runtime capability
- supports strict, reproducible state control
- lets the experiment distinguish:
  - `:nocache`
  - cold first run with an empty cache directory
  - warm second run with the same cache directory
- integrates cleanly with the current measured-report style

Cons:
- requires a small LiteRT-LM CLI/runtime patch

### Approach C: Skip runtime changes and only model cache-hot effects in the simulator

Pros:
- no device runtime modifications

Cons:
- weakest evidence
- duplicates the existing doc-modeled profile instead of improving it
- does not answer the user’s request for hardware-level measured speed changes

## Chosen design

Choose Approach B.

Implement an explicit `--cache_dir` CLI/runtime surface in LiteRT-LM, keep `--disable_cache` as the hard fail-fast override, and build a measured three-state cache sweep:

- `nocache`
- `cold_cache`
- `warm_cache`

The sweep runs on:

- `gemma270.cpu`
- `gemma270.npu`

## Experiment semantics

### Cache states

- `nocache`
  - pass `--disable_cache=true`
  - expected runtime state: `cache_dir=:nocache`
  - no cache files may be reused

- `cold_cache`
  - pass `--cache_dir=<dedicated dir>`
  - remove any prior cache files in that directory before the run
  - expect first-run cache creation cost

- `warm_cache`
  - pass the same `--cache_dir=<dedicated dir>`
  - do not delete the directory after `cold_cache`
  - expect cache reuse on the second run

### Validity rules

- Every run must preserve semantic validity:
  - `expected_output=OK` remains required
- If output is invalid, the sweep fails fast with the offending state and log path.
- If the runtime logs show `cache_dir=:nocache` when a cache directory was requested, fail.
- If the cache directory mode cannot be observed in logs, fail.

## Measurement rules

For each backend lane, collect:

- state id
- status
- latency ms
- response text
- log path
- cache directory path
- observed cache mode from logs
- whether cache-build markers were present
- whether cache-load markers were present

For the summary, compute:

- baseline state
- best state
- best latency ms
- best speedup vs baseline
- warm-vs-cold speedup

## Integration

### Runtime

Add `cache_dir` to the LiteRT-LM shared CLI settings and thread it into `CreateEngineSettings`.

Precedence:

1. `disable_cache=true` wins and forces `:nocache`
2. else, explicit `cache_dir` if provided
3. else, current default behavior

### Device execution helpers

Extend the `gemma270` CPU and NPU device helpers to accept:

- `cache_dir`
- `disable_cache`

Also add a small adb helper for bounded device-side directory cleanup.

### Reports

Produce two measured report families:

- `gemma270_cpu_cache_sweep_<date>`
- `gemma270_npu_cache_sweep_<date>`

Then add a combined hardware-profile surface that consumes the measured cache speedups and compares them with the current `doc_modeled_cache_hot` profile.

## Non-goals

- no GPU cache claims
- no broad multi-model cache sweep in this slice
- no silent fallback from cache mode requests
- no unmeasured replacement of existing measured HTP/VTCM winners

## Acceptance

This slice is complete when:

- LiteRT-LM exposes an explicit `cache_dir` surface
- CPU and NPU cache sweeps run on the connected device and emit JSON/Markdown/HTML artifacts
- summaries include before/after speedups and warm-vs-cold comparisons
- hardware-profile sweep can ingest measured cache speedups
- docs are updated with truthful results, including negative results if warm cache does not help
