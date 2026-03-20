# FastVLM and Gemma1B Cache plus Preload Audit

Date: 2026-03-17

## Existing reusable surface

The current repo already has the core ingredients needed to extend the Gemma270 cache work.

### Existing direct cache sweep pattern

Reference scripts:
- `scripts/run_live_device_gemma270_cpu_cache_sweep.py`
- `scripts/run_live_device_gemma270_npu_cache_sweep.py`

Shared experiment contract already implemented there:
- three explicit states: `nocache`, `cold_cache`, `warm_cache`
- deterministic `adb` cache-dir reset before `cold_cache`
- `disable_cache=True` for `nocache`
- build-marker enforcement for `cold_cache`
- load-marker enforcement for `warm_cache`
- uniform `report.json`, `report.md`, and `report.html` output

### Existing runtime cache plumbing

Reference file:
- `executor/device_workloads.py`

Already present:
- cache-dir parsing and cache observability extraction
- `cache_build_detected`
- `cache_load_detected`
- explicit cache-dir validation through `_validate_cache_expectation`
- `_adb_reset_dir` helper

Already plumbed model runners:
- `_run_fastvlm_cpu`
- `_run_fastvlm_npu`
- `_run_gemma1b_cpu`
- `_run_gemma1b_npu`
- `_run_gemma270_cpu`
- `_run_gemma270_npu`

Conclusion:
- the cache runner surface for FastVLM and Gemma1B is feasible without adding a new runtime flag or hidden fallback path

## What exists for FastVLM today

Reference scripts:
- `scripts/run_live_device_fastvlm_warm_state_study.py`
- `scripts/run_live_device_fastvlm_reset_state_study.py`

What is already measured:
- cold versus warm repeated runs
- reset-heavy behavior
- CPU versus NPU retained VLM manifests

What is missing:
- no direct Gemma270-style `nocache/cold_cache/warm_cache` sweep runner
- no report surface that proves cache-build/load semantics directly for FastVLM
- no direct per-cache-state speedup table aligned with the Gemma270 cache reports

FastVLM-specific risk:
- warm-state behavior exists, but that is not yet the same thing as explicit cache-build/cache-load validation

## What exists for Gemma1B today

Reference file:
- `executor/device_workloads.py`

What is already present:
- direct CPU and NPU execution helpers
- cache-dir parameter
- disable-cache parameter
- cache expectation validation

What is missing:
- no direct dedicated cache sweep runner for `gemma1b.cpu`
- no direct dedicated cache sweep runner for `gemma1b.npu`
- no dedicated tests mirroring the Gemma270 cache sweep tests
- no checked-in report family analogous to `gemma270_*_cache_sweep_20260316`

Gemma1B-specific expectation:
- CPU cache effect may be substantial
- hybrid NPU helper-cache effect may be small, similar to Gemma270

## What exists for preload today

Current related surfaces:
- warm-state studies for FastVLM and voice assistant
- model bootstrap and loading design docs

What is missing:
- no single explicit preload controller that can be toggled on/off for benchmarking
- no report that separates preload benefit from normal cache reuse benefit
- no end-to-end retained workload runner comparing `preload_off` versus `smart_preload_on`

## Recommended implementation hook points

### Reusable cache sweep logic

Create a shared helper module under:
- `scripts/model_cache_sweep_common.py`

Move into it:
- marker validation
- summary building
- report rendering
- row normalization

Then refactor:
- `run_live_device_gemma270_cpu_cache_sweep.py`
- `run_live_device_gemma270_npu_cache_sweep.py`

and implement matching runners for:
- `run_live_device_fastvlm_cpu_cache_sweep.py`
- `run_live_device_fastvlm_npu_cache_sweep.py`
- `run_live_device_gemma1b_cpu_cache_sweep.py`
- `run_live_device_gemma1b_npu_cache_sweep.py`

### Preload control

Create:
- `scripts/model_preload_controller.py`

The preload controller should:
- take an explicit list of models/manifests to warm
- measure preload duration
- expose on/off mode for benchmark runs
- expose reset/teardown
- fail explicitly if preload fails

### End-to-end comparison runner

Create:
- `scripts/run_preload_vs_no_preload_workloads.py`

This runner should:
- execute `vlm_one_shot`, `voice_assistant`, and `multimodal_rag`
- compare `preload_off` versus `preload_on`
- report first request and follow-up request behavior separately

## What should feed the final report

Primary direct reports to create:
- `fastvlm_cpu_cache_sweep_20260317`
- `fastvlm_npu_cache_sweep_20260317`
- `gemma1b_cpu_cache_sweep_20260317`
- `gemma1b_npu_cache_sweep_20260317`
- `preload_vs_no_preload_20260317_off`
- `preload_vs_no_preload_20260317_on`

Primary comparison questions:
- `nocache` vs `cold_cache`
- `nocache` vs `warm_cache`
- `cold_cache` vs `warm_cache`
- `preload_off` vs `preload_on`
- first request vs warmed steady-state

## Boundaries

This slice should not:
- invent unsupported backend claims
- hide flat or negative cache results
- merge preload gains into cache gains without separate measurement
- broaden to unrelated GPU qualification work

The clearest end state is:
- direct measured cache sweeps for FastVLM and Gemma1B
- explicit preload on/off runs
- refreshed workload-level comparison tables
- refreshed scheduler/profile ingestion using the new measured cache evidence
