# Gemma1B Large Live Closure

**Date:** March 19, 2026

## Summary

The `Gemma1B` large-workload closure was completed on live device after the Qualcomm USB link was restored. The result is **negative for paper promotion**:

- the current retained `voice_assistant` winner remains stronger
- the current retained `multimodal_rag` winner remains stronger
- all large `Gemma1B` response lanes failed bounded-quality execution by returning `No` when the probe expected `yes`

The paper should therefore remain unchanged for this branch.

## Live reports

Execution-repo report paths:

- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_large_voice_probe_live_20260319_seq1/report.json`
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_large_voice_probe_live_20260319_seq1/report.md`
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_large_rag_probe_live_20260319_seq1/report.json`
- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_large_rag_probe_live_20260319_seq1/report.md`

## Voice probe

Policy family:

- `gemma1b_large_voice_probe`

Policies run:

- `scheduler_gemma1b_large_voice_only`
- `static_retained_voice`
- `static_large_gemma1b_npu`
- `static_large_gemma1b_cpu`

Result:

- retained winner stayed `voice-assistant-hybrid-small`
- retained total latency: `1992.902 ms`
- per-step measured latencies:
  - `667.739 ms`
  - `670.048 ms`
  - `655.115 ms`

Large Gemma1B outcomes:

- scheduler-selected `voice-assistant-cpu-large`: failed on step 1
- static `voice-assistant-cpu-large`: failed on step 1
- static `voice-assistant-npu-large`: failed on step 1

Failure mode:

- process exited with `rc=134`
- the device logs show the model actually ran and then violated the bounded output check
- both CPU and NPU large lanes emitted:
  - `VLM_EVENT {"text":"No","type":"TOKEN"}`
  - expected output was `yes`

So this is not an adb failure and not a paper-only rejection. It is a real task-quality failure on the live bounded check.

## RAG probe

Policy family:

- `gemma1b_large_rag_probe`

Policies run:

- `scheduler_gemma1b_large_rag_probe`
- `static_retained_rag`
- `static_large_gemma1b_rag`

Result:

- scheduler selected the existing retained winner `multimodal-rag-mixed-cpu`
- scheduler total latency: `19352.7117 ms`
- static retained total latency: `19098.3152 ms`
- scheduler regret: `0.0`

Per-step measured latencies:

Scheduler-selected retained path:

- `6525.6614 ms`
- `6438.0398 ms`
- `6389.0105 ms`

Static retained path:

- `6349.2557 ms`
- `6350.1268 ms`
- `6398.9327 ms`

Large Gemma1B outcome:

- `static_large_gemma1b_rag` failed on step 1 with `rc=134`
- device log shows the large `gemma1b.npu` response stage ran, emitted `No`, and violated the expected `yes` bounded check

So the large Gemma1B RAG response lane is not promotable either.

## Under the hood

The strengthened control plane still behaved correctly:

- the scheduler surfaced large-workload control metadata for `Gemma1B` response lanes
- the large-workload probes exercised the explicit `gemma1b.npu` combo path
- on RAG, the scheduler correctly fell back to the retained `heterogeneous_npu_cpu_npu` winner because that remained the oracle-best feasible plan
- the phase-ownership gate and sparse-horizon gate did not hide the large lane; the large lane was actually executed and rejected by the live bounded output check

This is exactly the kind of evidence discipline the paper needs:

- stronger mechanism
- real live probe
- no promotion without a real win

## Decision

Do **not** replace the current paper cases with `Gemma1B` large workloads.

Keep:

- retained `voice_assistant` story centered on `voice-assistant-hybrid-small`
- retained `multimodal_rag` story centered on `multimodal-rag-mixed-cpu`
- `Gemma270` bounded NPU refinement where it is still the stronger backed lane-level result

Do **not** update the paper with new `Gemma1B` large-workload claims from this branch.

## Next step

If this branch is revisited, the next work should be model/runtime correctness on the large `Gemma1B` response lanes, not paper editing and not more scheduler promotion logic.
