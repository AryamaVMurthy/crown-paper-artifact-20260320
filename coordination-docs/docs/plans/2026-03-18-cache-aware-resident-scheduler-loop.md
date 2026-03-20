# Cache-Aware Resident Scheduler Loop

Date: March 18, 2026

## Goal

Implement and verify a calibration-driven cache-aware scheduler that:

- uses measured CPU cache, CPU thread, and NPU VTCM curves
- applies tuned execution metadata into the real device runners
- reasons about warm-preserved stages across repeated multimodal requests
- compares against the retained bounded cache-aware baseline on live streams

## Implemented slices

1. Resident-set scheduler in the planner
- objective:
  - `J(p, s_t) = L_base(p, s_t) - B_profile(p, s_t) - B_future_cache(p, s_t) + C_mem(p, s_t)`
- measured profile terms:
  - CPU thread speedup
  - CPU cache speedup
  - NPU cache speedup where observable
  - NPU VTCM speedup

2. Real execution propagation
- stage tuning metadata now reaches the device runners for:
  - `cache_dir`
  - `disable_cache`
  - `num_cpu_threads`
  - `LITERT_LM_QNN_VTCM_SIZE_MB`
  - `max_visual_tokens`

3. Preservation-aware correction
- future cache benefit is now awarded only to stages that the executor actually preserves warm for the given workload shape

4. Device-side cache directory preparation
- cached stages now create the requested device cache directory before execution

5. Guarded stream-validation mode
- live stage tuning now requires both:
  - a measured stage-level knob curve
  - a matching stream-level validation for that workload and stage
- current checked-in validation allows:
  - `voice_assistant / gemma270.npu / VTCM=8MB`
- current checked-in validation blocks:
  - unvalidated `fastvlm.cpu` cache tuning in VLM streams

## Verification

Passed on March 18, 2026:

- `python3 -m unittest tests.test_warm_set_scheduler tests.test_device_workloads -v`
- `python3 -m py_compile scheduler/planner.py executor/device_workloads.py executor/workloads.py`

## Live comparison outcome

Retained previous bounded positive:

- earlier `voice_repeat_hot` resident-set comparison showed a very small positive result when the scheduler only applied VTCM tuning inside the retained hybrid voice manifest

Corrected late reruns after the preservation-aware and cache-dir fixes:

- `voice_repeat_hot`
  - legacy: `1999.171 ms`
  - corrected resident-set: `3324.324 ms`
  - speedup: `0.60138x`

- `vlm_repeat_hot`
  - legacy: `15513.5024 ms`
  - corrected resident-set: `17827.5266 ms`
  - speedup: `0.87020x`

Guarded stream-validation reruns:

- `voice_repeat_hot`
  - first guarded holdout:
    - guarded scheduler: `1/3` pass
    - matched legacy: `0/3` pass
    - both failed at the same first-step Whisper instrumentation path
  - fresh matched rerun:
    - guarded scheduler: `1996.759 ms`
    - matched legacy: `1987.381 ms`
    - speedup: `0.99530x`
- `vlm_repeat_hot`
  - guarded scheduler: `16930.8969 ms`
  - matched legacy: `16036.7938 ms`
  - speedup: `0.94719x`

Whisper reset isolation:

- explicit reset (`am force-stop` + `pm clear`) before instrumentation:
  - `3/3` pass
- no reset before instrumentation:
  - `3/3` process-crash

This means the voice holdout failures were not caused by the reset path itself; they were transient app / instrumentation instability that affected both schedulers.

## Decision

Keep:

- the execution correctness fixes
- the calibration-driven scheduling machinery
- the explicit formulas and metadata plumbing
- the guarded stream-validation gate

Reject as a paper-positive result:

- the current preservation-aware resident-set controller revision
- the current guarded live scheduler configuration

Reason:

- after the corrections, matched live reruns regress against the retained bounded baseline
- the guarded controller is cleaner, but it still does not beat the matched legacy scheduler on live reruns
- the direct Whisper isolation result removes the simplest explanation that the reset path itself was structurally broken

## Similar systems to compare against

- `llm.npu`
  - single-model on-device NPU LLM inference
  - source: `https://xumengwei.github.io/files/ASPLOS25-NPU.pdf`
- `DistServe`
  - prefill/decode disaggregation for datacenter LLM serving
  - source: `https://arxiv.org/abs/2401.09670`
- `HeteroInfer`
  - heterogeneous mobile SoC characterization for LLM inference
  - source: `https://ipads.se.sjtu.edu.cn/zh/publications/sosp25-chen.pdf`

## Next best corrective action

Do not keep tuning this resident-set controller blindly.

Next justified loop:

1. isolate why cached FastVLM CPU is slower than the matched uncached baseline
2. isolate why the voice path can fail at the first Whisper instrumentation step under matched reruns
3. only continue if those regressions are root-caused with repeated evidence
