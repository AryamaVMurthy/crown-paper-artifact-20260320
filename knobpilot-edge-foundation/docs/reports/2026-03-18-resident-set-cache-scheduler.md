# Resident-Set Cache Scheduler

Date: March 18, 2026

## Goal

Implement a calibration-driven cache-aware scheduler that:

- keeps the current bounded multimodal manifest space
- tunes only first-order execution controls that already have measured curves
- pushes those tuning choices into the real device runners
- uses stream-aware resident-set logic instead of hardcoded score constants

## Implemented algorithm

For a selected manifest `p` under runtime state `s_t`, the scheduler computes a resident-set objective:

`J(p, s_t) = L_base(p, s_t) - B_profile(p, s_t) - B_future_cache(p, s_t) + C_mem(p, s_t)`

Where:

- `L_base(p, s_t)` is the calibrated simulator estimate already used by the retained scheduler
- `B_profile(p, s_t)` is the sum of measured first-order knob benefits applied to the selected manifest stages
- `B_future_cache(p, s_t)` is the expected future warm benefit from preserving resident stages
- `C_mem(p, s_t)` is the resident-memory overflow cost under the current headroom

Stage-level profile benefit is computed from measured sweeps only:

- CPU threads:
  - `B_threads = L_stage * (1 - 1 / speedup_threads)`
- CPU cache:
  - `B_cpu_cache = L_stage * (1 - 1 / speedup_cpu_cache)`
- NPU VTCM:
  - `B_vtcm = L_stage * (1 - 1 / speedup_vtcm)`

Future cache value is computed from measured warm evidence:

- `B_future_cache(stage) = warm_value_ms(stage) * reuse_density(stage, upcoming_queue)`

Memory cost is computed from measured stage memory and fitted latency-per-MB:

- `C_mem(stage) = max(0, resident_memory_mb + stage_memory_mb - memory_headroom_mb) * fitted_latency_per_mb`

Resident keep/evict rule:

- keep resident iff `B_future_cache(stage) > C_mem(stage)`

## Important design correction

The first implementation version let isolated knob gains reorder the whole manifest set. On `voice_repeat_hot`, that caused a bad switch from the retained hybrid manifest to the slower CPU-only manifest and regressed badly.

That version was rejected.

The retained implementation narrows the control boundary:

- manifest selection still follows the proven bounded scheduler path
- the new scheduler then applies calibrated stage tuning and resident-set actions to the chosen manifest

This preserves the retained manifest winners while still testing real cache/VTCM tuning on device.

## Real execution controls now wired end to end

The runner now accepts tuned manifest metadata and pushes it into the actual stage executors:

- `cache_dir`
- `disable_cache`
- `num_cpu_threads`
- `env_exports` including `LITERT_LM_QNN_VTCM_SIZE_MB`
- `max_visual_tokens`

Metadata schema used by the scheduler:

```json
{
  "stage_tuning": {
    "gemma270.npu": {
      "env_exports": {
        "LITERT_LM_QNN_VTCM_SIZE_MB": "8"
      },
      "selected_vtcm_size_mb": 8,
      "selected_vtcm_speedup": 1.093705
    }
  },
  "resident_decisions": {
    "whisper.cpu": {
      "warm_value_ms": 247.0,
      "reuse_density": 0.333333,
      "future_cache_benefit_ms": 82.333333,
      "memory_pressure_cost_ms": 0.0,
      "keep_resident": true
    }
  }
}
```

## Verification

Targeted unit verification:

- `python3 -m unittest tests.test_warm_set_scheduler tests.test_device_workloads tests.test_live_scheduler_streams.LiveSchedulerStreamsTest.test_scheduler_selected_manifest_metadata_is_applied -v`
- `python3 -m py_compile scheduler/planner.py executor/device_workloads.py eval/live_scheduler_streams.py`

Both passed on March 18, 2026.

Late rerun verification after the preservation-aware correction and device-side cache-dir preparation:

- `python3 -m unittest tests.test_warm_set_scheduler tests.test_device_workloads -v`
- `python3 -m py_compile scheduler/planner.py executor/device_workloads.py executor/workloads.py`

Both passed on March 18, 2026.

## Live device comparisons

### 1. `voice_repeat_hot`

Single-run comparison:

- legacy bounded scheduler:
  - `1977.223 ms`
- resident-set scheduler:
  - `1958.911 ms`
- speedup:
  - `1.00935x`

Artifacts:

- `docs/reports/resident_scheduler_compare_voice_repeat_hot_20260318_v2/summary.json`

Observed behavior:

- manifest stayed `voice-assistant-hybrid-small`
- scheduler applied `gemma270.npu` VTCM tuning with `8 MB`
- measured gain came from tuned execution metadata, not from changing the manifest

### 2. `voice_repeat_hot` repeated holdout

3-run holdout:

- legacy mean latency:
  - `1987.9177 ms`
- resident-set mean latency:
  - `1982.4890 ms`
- mean speedup:
  - `1.00274x`
- pass rate:
  - `3/3` for both

Artifacts:

- `docs/reports/resident_scheduler_compare_voice_repeat_hot_holdout_20260318/summary.json`

Interpretation:

- positive but small
- stable enough to keep as an implementation result
- too small to promote as a major paper headline without stronger follow-up

### 3. `rag_repeat_hot`

Single-run comparison:

- legacy bounded scheduler:
  - `18710.0148 ms`
- resident-set scheduler:
  - `18736.0348 ms`
- speedup:
  - `0.99861x`

Artifacts:

- `docs/reports/resident_scheduler_compare_rag_repeat_hot_20260318/summary.json`

Interpretation:

- effectively neutral to slightly negative
- not a keep as a positive result

### 4. `vlm_repeat_hot`

Both legacy and resident-set policies failed on March 18, 2026 because the selected `fastvlm.cpu` live path crashed with `rc=139` on the first cold step.

Artifacts:

- `docs/reports/resident_scheduler_compare_vlm_repeat_hot_20260318/`

Interpretation:

- this is a pre-existing live path instability, not a resident-set scheduler win or loss
- do not claim VLM cache-aware stream gains from this run

## Validation curve for VTCM

The VTCM choice was validated directly on the repeated voice stream rather than assumed from isolated sweeps.

Repeated `voice_assistant` hybrid stream totals:

- `0 MB`: `1967.793 ms`
- `2 MB`: `1967.543 ms`
- `4 MB`: `1966.780 ms`
- `8 MB`: `1949.729 ms`

Best retained stream-level setting:

- `8 MB`

Artifact:

- `docs/reports/voice_repeat_hot_vtcm_curve_20260318/summary.json`

This is important because it shows the retained `8 MB` choice is not only an isolated microbenchmark winner; it also remains best on the small repeated stream validation curve that was actually tested.

## March 18 late correction and decision

Two execution-correctness fixes were added after the first resident-set comparison:

- the scheduler now awards future cache value only to stages the executor can actually preserve warm
- cached stage execution now creates the requested device-side cache directory before launch

Those fixes are correct and should remain in the code path.

However, the matched late reruns on March 18, 2026 did **not** improve the retained live stream results:

### `voice_repeat_hot`

- legacy bounded scheduler:
  - `1999.171 ms`
- corrected resident-set scheduler:
  - `3324.324 ms`
- speedup:
  - `0.60138x`

Artifacts:

- `docs/reports/resident_scheduler_compare_voice_repeat_hot_20260318_v3/legacy_summary.json`
- `docs/reports/resident_scheduler_compare_voice_repeat_hot_20260318_v3/resident_set_summary.json`

Observed root-cause evidence:

- the slowdown came from execution, not from accounting terms
- on `step-002-voice-repeat`, the resident-set rerun showed:
  - Whisper CPU bundle: `load_ms=9 init_ms=320 transcribe_ms=989`
  - Gemma270 NPU primary: `prefill=21183 us decode=36273 us`
- the matched legacy rerun showed:
  - Whisper CPU bundle: `load_ms=6 init_ms=245 transcribe_ms=362`
  - Gemma270 NPU primary: `prefill=19346 us decode=30741 us`

### `vlm_repeat_hot`

- legacy bounded scheduler:
  - `15513.5024 ms`
- corrected resident-set scheduler:
  - `17827.5266 ms`
- speedup:
  - `0.87020x`

Artifacts:

- `docs/reports/resident_scheduler_compare_vlm_repeat_hot_20260318_v2/legacy_summary.json`
- `docs/reports/resident_scheduler_compare_vlm_repeat_hot_20260318_v2/resident_set_summary.json`

Important change:

- the resident-set path now passes instead of failing immediately because the cache directory is created before execution
- but the cached FastVLM CPU stream is still slower than the matched uncached legacy run in this rerun

## Keep / reject decision

Keep:

- the implementation work:
  - measured-curve-driven stage tuning metadata
  - executor-side propagation of VTCM, CPU threads, cache_dir, and visual-token settings
  - explicit device-side cache directory preparation
  - preservable-stage-aware resident accounting

Reject as a paper-positive result:

- the current preservation-aware resident-set scheduler revision

Reason:

- after the correction, the matched live reruns are slower than the retained legacy bounded scheduler on both `voice_repeat_hot` and `vlm_repeat_hot`
- this means the current controller is not a keep as a positive scheduling result even though the execution fixes themselves are valid

## Guarded stream-validation loop

After the preservation-aware regression, the scheduler was tightened again into a simpler guarded form:

- keep the retained bounded manifest chooser
- disable live preload planning when stream-validation mode is active
- apply stage tuning only if both conditions hold:
  - a measured stage-level curve exists
  - a matching stream-level validation exists for that workload and stage

On March 18, 2026, the checked-in stream-validation bank allowed only:

- `voice_assistant / gemma270.npu / selected_vtcm_size_mb = 8`

and explicitly blocked unvalidated local-best tuning such as:

- `vlm_one_shot / fastvlm.cpu / warm_cache`

### Matched live reruns for the guarded scheduler

`voice_repeat_hot`

- guarded scheduler:
  - `fail` in the first guarded holdout
  - the same first-step Whisper instrumentation failure also hit the matched legacy holdout
- first guarded holdout evidence:
  - resident-set holdout:
    - `1/3` pass
  - matched legacy holdout:
    - `0/3` pass
- fresh matched rerun after the isolation check:
  - guarded scheduler:
    - `1996.759 ms`
  - matched legacy bounded scheduler:
    - `1987.381 ms`
  - speedup:
    - `0.99530x`

Artifacts:

- `docs/reports/resident_scheduler_compare_voice_repeat_hot_20260318_v5/resident_set_summary.json`
- `docs/reports/resident_scheduler_compare_voice_repeat_hot_20260318_v5/legacy_summary.json`
- `docs/reports/resident_scheduler_compare_voice_repeat_hot_guarded_holdout_20260318/resident_set/holdout_report.json`
- `docs/reports/resident_scheduler_compare_voice_repeat_hot_guarded_holdout_20260318/legacy/holdout_report.json`
- `docs/reports/resident_scheduler_voice_recheck_20260318/resident_set/report.json`
- `docs/reports/resident_scheduler_voice_recheck_20260318/legacy/report.json`

`vlm_repeat_hot`

- guarded scheduler:
  - `16930.8969 ms`
- matched legacy bounded scheduler:
  - `16036.7938 ms`
- speedup:
  - `0.94719x`

Artifacts:

- `docs/reports/resident_scheduler_compare_vlm_repeat_hot_20260318_v4/resident_set_summary.json`
- `docs/reports/resident_scheduler_compare_vlm_repeat_hot_20260318_v4/legacy_summary.json`

### Decision on the guarded scheduler

Keep:

- the guarded scheduling rule itself
- the stream-validation bank machinery
- the suppression of unvalidated FastVLM CPU cache tuning

Reject as a paper-positive result:

- the current guarded live scheduler configuration

Reason:

- it is cleaner and more defensible than the earlier resident-set controller
- but it still does not produce a retained live speedup over the matched legacy bounded scheduler
- the guarded voice holdout failures are not scheduler-specific: the same `voice-assistant-hybrid-small` first-step Whisper path also failed under the matched legacy scheduler

## Comparison to prior systems

Two useful public comparison points:

- `llm.npu`:
  - focuses on single-model on-device LLM execution with chunked prefill, outlier handling, and NPU offload scheduling
  - paper: “Fast On-device LLM Inference with NPUs,” ASPLOS 2025
  - source used here: https://xumengwei.github.io/files/ASPLOS25-NPU.pdf
- `DistServe`:
  - focuses on prefill/decode disaggregation across separate servers/GPUs for datacenter serving
  - paper: “DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving”
  - source used here: https://arxiv.org/abs/2401.09670

This scheduler is different in the retained implementation:

- it schedules bounded end-to-end multimodal manifests, not a single LLM engine
- it directly tunes CPU cache and NPU VTCM from measured device curves
- it carries those tuned decisions into the real device runners
- it reasons about resident state across request streams instead of only per-request execution

## Decision

Keep:

- the implementation
- the exact formula and metadata path
- the execution-path wiring
- the bounded positive result on `voice_repeat_hot`
- the VTCM stream-validation curve showing `8 MB` remains best on that retained stream

Do not promote yet as a strong paper result:

## Whisper reset isolation

To separate runner instability from scheduler effects, the Whisper instrumentation path was rerun directly on March 18, 2026 with and without the explicit app-state reset sequence used by the live voice workload.

Observed direct instrumentation behavior:

- with explicit reset (`am force-stop` + `pm clear`):
  - `3/3` runs completed instrumentation successfully
  - instrumentation output ended with `OK (2 tests)`
- without explicit reset:
  - `3/3` runs returned `shortMsg=Process crashed.`

Artifact:

- `docs/reports/whisper_reset_isolation_20260318/summary.json`

Interpretation:

- the reset path is necessary for a clean Whisper instrumentation launch
- the guarded voice holdout failures were therefore not caused by the reset sequence itself
- they are better explained as transient app / instrumentation instability that affected both the guarded and legacy scheduler runs

- overall stream-level speedup is still too small
- `rag_repeat_hot` is neutral/slightly negative
- `vlm_repeat_hot` remains blocked by a pre-existing live CPU-path crash

## Next best follow-up

If this line continues, the best next move is not another broad rewrite. It is:

1. close the `fastvlm.cpu` live crash on repeated cold start
2. test whether FastVLM CPU cache reuse can produce a larger real stream gain than the current VTCM-only voice gain
3. only then decide whether this scheduler belongs in the paper as a promoted result
