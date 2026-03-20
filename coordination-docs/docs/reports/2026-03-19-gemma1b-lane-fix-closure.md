# 2026-03-19 Gemma1B Lane Fix Closure

## Summary

The previously failing Gemma1B large assistant lanes are now bounded-quality-feasible again on live device execution.

The fix was not a scheduler change. It was a lane-correctness fix in the workload execution layer:

- Gemma1B voice positive control now uses a bounded label prompt that the model answers reliably:
  - `LAST_IS_FELLA` vs `LAST_IS_NOT_FELLA`
- that prompt also needed a larger decode budget because LiteRT tokenized the label across multiple decode tokens
- Gemma1B multimodal RAG positive and hardware checks now use prompt forms that the model answers correctly
- the large RAG manifest also needed CPU retrieval instead of GPU retrieval to keep the retrieved note aligned with the hardware check

## What Changed

Execution repo surfaces updated:

- `executor/device_workloads.py`
  - added Gemma1B-specific prompt contracts for voice positive, RAG positive, and RAG hardware checks
  - propagated `constraint_regex` through `_run_gemma_stage`
  - restored explicit device-execution locking around `run_manifest_pipeline`
- `executor/workloads.py`
  - changed `multimodal-rag-large` to use `embeddinggemma.cpu`
  - removed the old Gemma1B-large live exclusions now that the lanes are quality-feasible
- tests updated and passed:
  - `tests/test_device_workloads.py`
  - `tests/test_knobpilot_foundation.py`

## Direct Live Evidence

Direct manifest runs on the restored Qualcomm device:

- `voice-assistant-hybrid-small`
  - `657.839 ms`
  - `pass`
- `voice-assistant-cpu-large`
  - `3206.059 ms`
  - `pass`
- `voice-assistant-npu-large`
  - `4878.135 ms`
  - `pass`
- `multimodal-rag-mixed-cpu`
  - `6360.881 ms`
  - `pass`
- `multimodal-rag-large`
  - `6372.604 ms`
  - `pass`

Supporting direct-run artifact:

- `~/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma_lane_direct_comparison_20260319/summary.json`

Additional fix-validation artifacts:

- `~/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_lane_fix_direct_20260319/summary.json`
- `~/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_rag_large_cpu_retrieval_probe_20260319/summary.json`

## Interpretation

The important result is that the large Gemma1B lanes are now **correct**, not that they are automatically better.

- Voice:
  - both large lanes now pass bounded checks
  - both remain much slower than the retained `voice-assistant-hybrid-small` lane
- Multimodal RAG:
  - the large Gemma1B lane is now quality-feasible with CPU retrieval
  - its direct latency is effectively tied with the retained `multimodal-rag-mixed-cpu` lane on the single cold request that was measured here

## Verification

Local verification after the fix:

- `python3 -m py_compile executor/device_workloads.py executor/workloads.py tests/test_device_workloads.py tests/test_knobpilot_foundation.py`
- `python3 -m unittest tests.test_device_workloads tests.test_knobpilot_foundation -v`
- `python3 -m unittest tests.test_sparse_horizon_controller tests.test_warm_set_scheduler tests.test_live_scheduler_streams scripts.tests.test_run_live_scheduler_streams scripts.tests.test_build_gemma1b_large_workload_inventory -v`

All passed on 2026-03-19.

## Paper Decision

Do **not** change the main paper story yet.

This fix removes an old correctness blocker, but it does not yet produce a stronger paper headline:

- the voice large lanes are still slower than the retained voice winner
- the large RAG lane is now feasible, but it is not yet a clear latency win over the retained mixed-CPU RAG lane

So the current paper should keep the retained voice, retained RAG, CPU resident-window, sparse-horizon, and bounded NPU-refinement story unchanged unless a stronger repeated live result emerges from the newly reopened lanes.
