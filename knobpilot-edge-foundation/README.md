# SM8750 Edge AI Lab

Public snapshot of the `SM8750` Qualcomm QIDK bring-up work for:
- `VLM`: `FastVLM-0.5B`
- `LLM`: `Gemma3-1B-IT`, `gemma-3-270m-it`
- `Embedding / RAG`: `embeddinggemma-300m`
- `STT`: Whisper Tiny via WhisperKit on Android

This repo packages the source changes, verified benchmark logs, and runbooks from the working device sessions on `2026-03-15`, the checked-in KnobPilot live-device closure on `2026-03-16`, and the repeated live-device holdout plus grounded quality closures on `2026-03-16`.

## Repo Integrity

The public repo does not ship upstream prebuilt LiteRT-LM binary bundles.

- `third_party/litert-lm/prebuilt/` contains build metadata and a manifest only.
- Broken Git LFS pointers were removed so `git clone` and GitHub ZIP download work without Git LFS.
- If you need those prebuilts, fetch them from the upstream LiteRT-LM release flow or rebuild them locally.

## Verified Backend Matrix

| Model / pipeline | CPU | GPU | NPU | Notes |
| --- | --- | --- | --- | --- |
| `FastVLM-0.5B` | PASS | FAIL | PASS | End-to-end VLM works on CPU and NPU. GPU decode logits are invalid. |
| `Gemma3-1B-IT` | PASS with caveat | FAIL | PASS (hybrid) | CPU executes and answers general prompts, but exact-output prompts are inconsistent. NPU uses the main transformer on Qualcomm NPU with aux/embedder on CPU. |
| `gemma-3-270m-it` | PASS | BLOCKED | PASS (hybrid) | Small Gemma lane is working end to end on CPU and hybrid NPU. |
| `embeddinggemma-300m` retrieval | PASS | PASS | FAIL | Retrieval pipeline is verified on CPU and GPU. |
| Whisper Tiny STT | PASS | n/a | PASS (hybrid) | Android WhisperKit path works on CPU and Qualcomm NPU. |

The detailed matrix with linked evidence is in [verified_backend_matrix_20260315.md](docs/reports/verified_backend_matrix_20260315.md).

## What Is In This Repo

- `android-app/`: Android app and WhisperKit STT integration.
- `third_party/litert/`: LiteRT runtime source snapshot with Qualcomm GPU/NPU related edits.
- `third_party/litert-lm/`: LiteRT-LM runtime source snapshot with FastVLM and Gemma execution changes.
- `stage/`, `executor/`, `variant_catalog/`, `simulator/`, `scheduler/`, `eval/`, `paper/`: KnobPilot-Edge control-plane foundation for manifests, discrete variants, prediction, scheduling, and bounded autoresearch.
- `scripts/`: device run helpers, model download helpers, and FastVLM evaluation scripts.
- `benchmarks/`: raw verification logs and XML results that back the matrix.
- `docs/reports/`: human-readable reports for LiteRT and Whisper STT status.
- `docs/runbooks/`: concrete instructions for the verified `CPU` and `NPU` paths.

## Start Here

1. Read the [verified backend matrix](docs/reports/verified_backend_matrix_20260315.md).
2. Use the [SM8750 runbook](docs/runbooks/sm8750_verified_runs.md) for the working CPU/NPU flows.
3. Check the raw logs in:
   - [benchmarks/litert_matrix_20260314/logs](benchmarks/litert_matrix_20260314/logs)
   - [benchmarks/stt_matrix_20260315](benchmarks/stt_matrix_20260315)
4. Use the [KnobPilot-Edge foundation runbook](docs/runbooks/knobpilot_edge_foundation.md) to emit the seed bundle, the measured bundle, and the bounded autoresearch loop.
5. Inspect the current measured outputs in [docs/reports/knobpilot_measured_bundle_20260316/report.md](docs/reports/knobpilot_measured_bundle_20260316/report.md), [docs/reports/knobpilot_measured_bundle_20260316/simulator_verification.html](docs/reports/knobpilot_measured_bundle_20260316/simulator_verification.html), [docs/reports/knobpilot_measured_bundle_20260316/autoresearch_ledger.json](docs/reports/knobpilot_measured_bundle_20260316/autoresearch_ledger.json), and [docs/reports/knobpilot_measured_bundle_20260316/autoresearch_interval_schedule.json](docs/reports/knobpilot_measured_bundle_20260316/autoresearch_interval_schedule.json).
6. Inspect the strict acceptance audits in [docs/reports/knobpilot_measured_bundle_20260316/acceptance_report.md](docs/reports/knobpilot_measured_bundle_20260316/acceptance_report.md), [docs/reports/knobpilot_end_to_end_20260316/acceptance_report.md](docs/reports/knobpilot_end_to_end_20260316/acceptance_report.md), the live-device closure at [docs/reports/knobpilot_end_to_end_live_20260316/acceptance_report.md](docs/reports/knobpilot_end_to_end_live_20260316/acceptance_report.md), and the repeated holdout acceptance at [docs/reports/knobpilot_end_to_end_live_holdout_20260316/acceptance_report.md](docs/reports/knobpilot_end_to_end_live_holdout_20260316/acceptance_report.md).
The live bundle now includes:
- a grounded 9-case quality suite
- a curated 5-case exact-output GQA slice
- a broader deterministic 20-case GQA study scored with the benchmark-side matcher

The repeated holdout now proves the manifest-faithful live suite is stable across both runs: all `3` selected workloads, all `7` retained stage probes, the grounded `9`-case quality suite, the curated `5`-case GQA slice, and the broader deterministic `20`-case GQA study remain stable, with the broader study holding at `0.60` accuracy against the explicit `0.55` floor on both runs.
7. Inspect the standalone broader FastVLM NPU benchmark at [docs/reports/fastvlm_live_device_gqa_benchmark_20260316/report.md](docs/reports/fastvlm_live_device_gqa_benchmark_20260316/report.md). The checked-in run covers `50` live-device GQA cases, scores `32/50`, and measures `0.64` accuracy against the explicit `0.55` floor with `157.64 ms` mean latency.
8. Inspect the live mixed-stream scheduler report at [docs/reports/live_scheduler_streams_20260316/report.md](docs/reports/live_scheduler_streams_20260316/report.md). This is the current strongest stream-level evidence:
   - the bounded support-aware, cache-aware scheduler now finishes the 4-step stream at `17210.45 ms` with `0.0 ms` measured regret
   - the bounded support-aware, cache-oblivious scheduler also stays at `0.0 ms` regret but is slower at `17542.20 ms`; both now choose the same manifest sequence, so this delta should be treated as run-level variance, not a new policy win
   - the support-oblivious scheduler fails immediately by selecting `multimodal-rag-cpu` on the cold first step
9. Inspect the voice-specific stream ablations at [docs/reports/live_scheduler_streams_voice_repeat_hot_20260316/report.md](docs/reports/live_scheduler_streams_voice_repeat_hot_20260316/report.md) and [docs/reports/live_scheduler_streams_voice_reset_cold_20260316/report.md](docs/reports/live_scheduler_streams_voice_reset_cold_20260316/report.md). These bounded live-device runs show that repeated `voice_assistant` requests stay on `voice-assistant-hybrid-small` with `0.0 ms` regret whether the stream preserves hot state or resets cold between steps, so current cache-awareness does not materially change the best voice plan.
10. Inspect the VLM-specific stream ablations at [docs/reports/live_scheduler_streams_vlm_repeat_hot_20260316/report.md](docs/reports/live_scheduler_streams_vlm_repeat_hot_20260316/report.md), [docs/reports/live_scheduler_streams_vlm_reset_cold_20260316/report.md](docs/reports/live_scheduler_streams_vlm_reset_cold_20260316/report.md), [docs/reports/live_scheduler_streams_vlm_reset_cold_rerun_20260316/report.md](docs/reports/live_scheduler_streams_vlm_reset_cold_rerun_20260316/report.md), [docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_20260316/report.md](docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_20260316/report.md), [docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/report.md](docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/report.md), the aggregated holdout at [docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_holdout_20260316/holdout_report.md](docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_holdout_20260316/holdout_report.md), and the direct paired reset benchmark at [docs/reports/fastvlm_reset_state_study_20260316/report.md](docs/reports/fastvlm_reset_state_study_20260316/report.md). These runs now separate four bounded cases:
   - the repeated-hot VLM stream stays fully stable, with all policies selecting `vlm-one-shot-cpu-small` at `0.0 ms` regret
   - the earlier reset-state VLM streams reproduce intermittent `Segmentation fault` failures on the same `vlm-one-shot-cpu-small` CPU command while only resetting scheduler hot-state
   - the true-reset VLM streams and holdout delete the known FastVLM runtime cache artifacts before every measured VLM execution, and they now show intermittent CPU instability plus a strong reset-specific oracle flip toward `vlm-one-shot-npu-small` on later steps
   - the direct paired reset benchmark isolates the same CPU and NPU manifests outside the stream runner and shows both are stable across `5/5` repeated true-reset runs, with `vlm-one-shot-npu-small` only marginally faster at `5637.01 ms` versus `5640.61 ms`; that means the remaining paper gap is a stream-level interaction, not a clean isolated reset-speed win
11. Inspect the direct FastVLM warm-state study at [docs/reports/fastvlm_warm_state_study_20260316/report.md](docs/reports/fastvlm_warm_state_study_20260316/report.md). This is the current strongest evidence for correcting the cache-aware model:
   - warmed `vlm-one-shot-cpu-small` averages `5004.64 ms`
   - warmed `vlm-one-shot-npu-small` averages `5661.06 ms`
   - the best cold and warm manifest is still CPU, so the scheduler must not assume a warm NPU flip
12. Inspect the exhaustive knob-sweep simulator surface at [docs/reports/knobpilot_knob_sweep_20260316/report.md](docs/reports/knobpilot_knob_sweep_20260316/report.md). The checked-in run evaluates `96,048` feasible manifest/scenario rows across `4` runtime states and exposes best-by-latency, best-by-score, latency-quality frontiers, and hardware-level optimization targets.
11. Inspect the measured live device CPU thread sweep at [docs/reports/gemma270_cpu_thread_sweep_20260316/report.md](docs/reports/gemma270_cpu_thread_sweep_20260316/report.md). The checked-in run measures `gemma270.cpu` at `1,2,4,8` threads and finds the best latency at `8` threads with a real `1.172x` speedup over `1` thread.
12. Inspect the measured Gemma270 NPU HTP full sweep at [docs/reports/gemma270_npu_htp_full_sweep_20260316/report.md](docs/reports/gemma270_npu_htp_full_sweep_20260316/report.md). The checked-in run measures all `10` public Qualcomm HTP modes on the verified Gemma270 NPU lane and finds `burst` best at `52.74 ms`, about `6.00x` faster than `default`, `1.67x` faster than `balanced`, and `1.22x` faster than `sustained_high_performance`.
13. Inspect the measured Gemma270 CPU cache sweep at [docs/reports/gemma270_cpu_cache_sweep_20260316/report.md](docs/reports/gemma270_cpu_cache_sweep_20260316/report.md). The checked-in run measures `nocache`, `cold_cache`, and `warm_cache` on the same verified Gemma270 CPU lane and finds `warm_cache` best at `749.724 ms`, a real `2.063x` speedup over `nocache`.
14. Inspect the measured Gemma270 NPU helper-cache sweep at [docs/reports/gemma270_npu_cache_sweep_20260316/report.md](docs/reports/gemma270_npu_cache_sweep_20260316/report.md). The checked-in run proves the hybrid NPU fix end to end by building helper cache files for `TF_LITE_AUX` and `TF_LITE_EMBEDDER` on the cold run and loading both on the warm run. The measured latency gain is small, `1.036x` warm versus cold, because the main transformer remains a precompiled Qualcomm NPU bundle and only the CPU helper subgraphs benefit.
15. Inspect the measured Gemma270 NPU VTCM sweep at [docs/reports/gemma270_npu_vtcm_sweep_20260316/report.md](docs/reports/gemma270_npu_vtcm_sweep_20260316/report.md). The checked-in run measures `0,2,4,8 MB` VTCM settings on the same verified Gemma270 NPU lane and finds `8 MB` best at `49.656 ms`, about `1.094x` faster than the `0 MB` baseline.
16. Inspect the simulator-backed hardware profile sweeps at [docs/reports/knobpilot_hardware_profile_sweep_20260316/report.md](docs/reports/knobpilot_hardware_profile_sweep_20260316/report.md), [docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.md](docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/report.md), [docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316/report.md](docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316/report.md), and [docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316/report.md](docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316/report.md). The newest measured-cache run evaluates `864,432` rows and promotes `measured_cpu_cache_warm` to the best checked-in nominal profile for all three retained workloads.
17. Inspect the combined Gemma270 NPU `HTP × VTCM` sweep at [docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/report.md](docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/report.md). The bounded `20`-row run shows an explicit negative result for knob stacking: `burst + 0 MB` is the fastest measured combination at `49.459 ms`, so the individually best HTP and VTCM settings do not stack into a new winner on this lane.
18. Inspect the measured Gemma270 NPU HVX sweep at [docs/reports/gemma270_npu_hvx_sweep_20260316/report.md](docs/reports/gemma270_npu_hvx_sweep_20260316/report.md). The checked-in run measures `0,1,2,4` HVX-thread settings on the same verified Gemma270 NPU lane and finds `2` threads marginally best at `51.324 ms`, only `1.0013x` faster than the `0` baseline, so this knob is effectively flat for the retained single-model lane.
19. Inspect the measured Gemma270 NPU graph-priority sweep at [docs/reports/gemma270_npu_graph_priority_sweep_20260316/report.md](docs/reports/gemma270_npu_graph_priority_sweep_20260316/report.md). The checked-in run measures `default,low,normal,normal_high,high` and finds `default` best at `49.498 ms`; every non-default priority is slower, which matches the repo/docs expectation that graph priority is mainly for contention management, not isolated single-model latency.
20. Inspect the streaming hardware profile sweep with measured HVX evidence at [docs/reports/knobpilot_hardware_profile_sweep_measured_hvx_20260316/report.md](docs/reports/knobpilot_hardware_profile_sweep_measured_hvx_20260316/report.md). The checked-in run evaluates `1,536,768` rows and shows that adding measured HVX profiles does not change any workload winner relative to the earlier measured-VTCM surface.
21. Run the one-command repo pipeline with `python3 scripts/run_knobpilot_end_to_end.py --output-dir /tmp/knobpilot_end_to_end`, or inspect the checked-in examples at [docs/reports/knobpilot_end_to_end_20260316/status.md](docs/reports/knobpilot_end_to_end_20260316/status.md), [docs/reports/knobpilot_end_to_end_live_20260316/status.md](docs/reports/knobpilot_end_to_end_live_20260316/status.md), and [docs/reports/knobpilot_end_to_end_live_holdout_20260316/status.md](docs/reports/knobpilot_end_to_end_live_holdout_20260316/status.md).
22. Read the consolidated technical paper at [docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md](docs/reports/2026-03-16-sm8750-edge-ai-lab-paper.md) for the end-to-end experiment history, methods, benchmark tables, figures, failures, and artifact map.
23. Use [docs/reports/knobpilot_foundation_status_20260316.md](docs/reports/knobpilot_foundation_status_20260316.md) for the consolidated completion and verification snapshot.

## Models

Model binaries are intentionally not checked into this public repo. Download them separately:

- `litert-community/FastVLM-0.5B`
- `litert-community/Gemma3-1B-IT`
- `litert-community/gemma-3-270m-it`
- `litert-community/embeddinggemma-300m`
- `argmaxinc/whisperkit-litert`
- `qualcomm/Whisper_Tiny_En`

For FastVLM, this repo already includes a pinned downloader helper:
- [scripts/download_pinned_model.sh](scripts/download_pinned_model.sh)

## Truthful Constraints

- No model is currently verified on all three of `CPU + GPU + NPU`.
- The accepted Qualcomm `NPU` lanes here are hybrid when required: the main model path runs on NPU, while unsupported helper pieces remain on CPU.
- The repo includes failures and caveats, not just passes, because the bring-up work is meant to be reproducible and inspectable.
- The measured KnobPilot bundle uses checked-in reports and logs as its evidence source. Its workload speedups are calibrated stage-composed comparisons from measured stage lanes, not fresh end-to-end device reruns.
- The checked-in live KnobPilot closure at `docs/reports/knobpilot_end_to_end_live_20260316/` reruns the selected workloads and seven stage probes on the real `SM8750` device and records the resulting acceptance/status artifacts separately from the measured bundle. The current selected manifests are `vlm-one-shot-cpu-small`, `voice-assistant-hybrid-small`, and `multimodal-rag-mixed-cpu`.
- The checked-in live scheduler baseline suites at `docs/reports/live_scheduler_baselines_*_20260316/` are the main ranking-quality evidence for the bounded workload set. They currently show `0.0 ms` scheduler regret on all three retained workloads, with prediction errors of about `35.78 ms` for `vlm_one_shot`, `51.96 ms` for `voice_assistant`, and `288.24 ms` for `multimodal_rag`.
- The repo now also includes a bounded mixed-stream live scheduler report at `docs/reports/live_scheduler_streams_20260316/`. In the current measured 4-step stream:
  - the support-aware, cache-aware scheduler now stays at `0.0 ms` measured total regret and selects the same manifest sequence as the cache-oblivious policy
  - the support-aware, cache-oblivious scheduler also stays at `0.0 ms` regret; the current checked-in totals are `17210.45 ms` for cache-aware and `17542.20 ms` for cache-oblivious, but because both choose the same manifests this should be treated as run-level variance rather than a distinct policy win
  - the support-oblivious scheduler fails immediately by selecting `multimodal-rag-cpu` on the cold first step
- The repo now also includes two bounded voice-only live stream ablations at `docs/reports/live_scheduler_streams_voice_repeat_hot_20260316/` and `docs/reports/live_scheduler_streams_voice_reset_cold_20260316/`. In both the repeated-hot and reset-cold 3-step voice streams, every checked-in policy selects `voice-assistant-hybrid-small` with `0.0 ms` regret on every step. That is a useful negative result: with the current retained manifests and preserved-state semantics, cache-awareness does not materially change the best voice plan.
- The repo now also includes bounded VLM-only live stream ablations at `docs/reports/live_scheduler_streams_vlm_repeat_hot_20260316/`, `docs/reports/live_scheduler_streams_vlm_reset_cold_20260316/`, `docs/reports/live_scheduler_streams_vlm_reset_cold_rerun_20260316/`, `docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_20260316/`, `docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/`, the repeated holdout at `docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_holdout_20260316/`, and the direct paired reset benchmark at `docs/reports/fastvlm_reset_state_study_20260316/`. In the repeated-hot 3-step VLM stream, every checked-in policy selects `vlm-one-shot-cpu-small` with `0.0 ms` regret and the run stays fully stable. The earlier reset-state runs expose intermittent `Segmentation fault` failures while only resetting scheduler hot-state. The true-reset stream runs and holdout go further by deleting the known FastVLM runtime cache artifacts before every measured VLM execution, and the 3-run holdout still shows `scheduler_support_cache_aware` at `8/9` oracle flips and `scheduler_support_cache_oblivious` failing `1/3` runs. But the new direct paired reset benchmark shows both retained manifests pass `5/5` repeated true-reset runs, with `vlm-one-shot-npu-small` only marginally faster than CPU. That is a stronger bounded conclusion than either artifact alone: reset state clearly matters at the stream level, but the repo does not yet claim a simple isolated reset-latency rule or a fully root-caused cold-start failure model.
- The repo now also includes a direct FastVLM warm-state study at `docs/reports/fastvlm_warm_state_study_20260316/`. It shows that warmed `vlm-one-shot-cpu-small` averages `5004.64 ms`, warmed `vlm-one-shot-npu-small` averages `5661.06 ms`, and the best cold and warm manifest remains CPU. That is the measured reason the corrected cache-aware scheduler no longer flips `vlm_one_shot` to the NPU path.
- The live-device harness now fails fast if Whisper app-state reset hangs. `adb shell am force-stop` and `adb shell pm clear` are timeout-bounded and logged explicitly instead of leaving the stream runner hanging indefinitely.
- The checked-in live and repeated-holdout closures now use grounded semantic probes for the retained Gemma checks: `vlm_one_shot` uses a grounded caption yes/no pair, `voice_assistant` uses a stable transcript yes/no pair, and `multimodal_rag` uses caption yes/no checks plus an exact retrieval-side hardware classification probe. Those workloads fail fast if Gemma stops answering the retained questions correctly.
- The checked-in live closure now adds two grounded quality layers:
  - a 9-case quality suite: four VLM cases, two voice cases, and three multimodal-RAG cases
  - a curated 5-case GQA slice executed on the real FastVLM NPU path with explicit first-token-normalized comparison
  - a broader deterministic 20-case GQA study executed on the same real FastVLM NPU path and scored with `lfm2vl_bench.eval_gqa.is_correct_gqa_answer`
- The repo also includes a standalone broader FastVLM NPU benchmark at `docs/reports/fastvlm_live_device_gqa_benchmark_20260316/`, covering `50` live-device GQA cases at `0.64` measured accuracy and `157.64 ms` mean latency against the explicit `0.55` minimum-accuracy gate.
- The repo now also includes an exhaustive KnobPilot sweep surface at `docs/reports/knobpilot_knob_sweep_20260316/`, covering `96,048` manifest/scenario rows across `4` runtime states. In the current calibrated simulator, the nominal best-latency winners are `vlm_one_shot=vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1`, `voice_assistant=voice_assistant__whisper.cpu@whisper.chunk2.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out128`, and `multimodal_rag=multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out128`, with nominal speedups of `1.0x`, `1.685x`, and `1.080x` respectively. The strongest gains in that sweep now come from warm-cache runtime states rather than nominal-state plan changes.
- The repo now also includes a measured live CPU-thread sweep at `docs/reports/gemma270_cpu_thread_sweep_20260316/`. On the connected `SM8750`, `gemma270.cpu` improves from `823.44 ms` at `1` thread to `702.89 ms` at `8` threads, a real `1.172x` speedup with valid exact-output responses at all four tested thread counts.
- The repo now also includes a measured Gemma270 NPU HTP full sweep at `docs/reports/gemma270_npu_htp_full_sweep_20260316/`. All `10` public Qualcomm HTP modes stayed semantically valid on-device, and `burst` was the fastest measured mode at `52.74 ms`, about `6.00x` faster than `default`.
- The repo now also includes a measured Gemma270 NPU VTCM sweep at `docs/reports/gemma270_npu_vtcm_sweep_20260316/`. All `4` tested VTCM settings stayed semantically valid on-device, and `8 MB` was the fastest measured setting at `49.656 ms`, about `1.094x` faster than the `0 MB` baseline.
- The repo now also includes a measured Gemma270 NPU `HTP × VTCM` combo sweep at `docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/`. In the current `20`-row bounded cross-product, `burst + 0 MB` is the fastest measured combination at `49.459 ms`, which means the individually best HTP and VTCM settings do not stack into a faster combo on this lane.
- The repo now also includes a measured Gemma270 NPU HVX sweep at `docs/reports/gemma270_npu_hvx_sweep_20260316/`. All `4` tested HVX settings stayed semantically valid on-device, but the best setting, `2` threads at `51.324 ms`, is only `1.0013x` faster than the `0` baseline, so this knob is effectively flat on the retained single-model lane.
- The repo now also includes a measured Gemma270 NPU graph-priority sweep at `docs/reports/gemma270_npu_graph_priority_sweep_20260316/`. All `5` tested priorities stayed semantically valid on-device, and `default` remained fastest at `49.498 ms`; all non-default priorities were slower, so this knob should stay at default unless the workload is actually contending with other graphs.
- The repo now also includes measured cache-state sweeps:
  - `docs/reports/gemma270_cpu_cache_sweep_20260316/` shows a strong CPU warm-cache win on the retained Gemma270 CPU lane: `1546.96 ms` with cache disabled, `1028.83 ms` on cold-cache build, and `749.72 ms` on warm-cache load, for a real `2.063x` speedup over `nocache`.
  - `docs/reports/gemma270_npu_cache_sweep_20260316/` proves that hybrid NPU helper-cache propagation now works end to end. The cold run builds `tf_lite_aux` and `tf_lite_embedder` XNNPACK cache files, and the warm run loads both. The measured effect is intentionally reported as small, `1.036x` warm versus cold, because the main transformer remains a precompiled Qualcomm NPU bundle and only the CPU helper subgraphs benefit.
- The repo now also includes two simulator-backed hardware profile sweeps:
  - `docs/reports/knobpilot_hardware_profile_sweep_20260316/` is the earlier doc-modeled hardware-profile surface over `480,240` rows. In the current evidence set, the nominal best profile is `doc_modeled_cache_hot` for all three retained workloads.
  - `docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/` is the measured-HTP streaming surface over `1,344,672` rows. In the current evidence set, adding measured Gemma270 HTP profiles does not change the nominal best-profile winners: all three still prefer `doc_modeled_cache_hot`.
  - `docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316/` is the measured-VTCM streaming surface over `768,384` rows. After the corrected cold-start calibration, adding measured Gemma270 VTCM profiles still does not change the nominal best-profile winners: all three still prefer `doc_modeled_cache_hot`.
  - `docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316/` is the measured-cache streaming surface over `864,432` rows. In the current evidence set, measured CPU warm-cache becomes the nominal best profile for all three retained workloads.
  - `docs/reports/knobpilot_hardware_profile_sweep_measured_hvx_20260316/` is the measured-HVX streaming surface over `768,384` rows. In the current evidence set, adding measured HVX profiles does not change any nominal winner relative to the measured-VTCM surface.
- The checked-in repeated holdout closure at `docs/reports/knobpilot_end_to_end_live_holdout_20260316/` reruns the selected workloads, the seven stage probes, the 9-case quality suite, the 5-case GQA slice, and the 20-case GQA study twice in sequence with cooldowns and records explicit stability checks for workload outputs, stage-probe outputs, quality-case outputs, exact-slice outputs, and broader-study outputs.
- The current simulator verification report combines analytic stage backtesting with a calibrated leave-one-out FastVLM variant holdout check, while the live holdout bundle adds repeated on-device stability evidence plus the curated slice and the broader 20-case GQA study. The repo still does not claim a full large-scale dataset benchmark sweep.
