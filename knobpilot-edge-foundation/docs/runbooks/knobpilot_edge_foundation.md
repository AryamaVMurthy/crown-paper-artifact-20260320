# KnobPilot-Edge Foundation Runbook

This runbook covers the new control-plane foundation added on top of the existing public snapshot.

## Emit the default bundle

```bash
python3 scripts/build_knobpilot_bundle.py \
  --output-dir /tmp/knobpilot_bundle
```

Expected outputs:

- `registry.json`
- `variants.json`
- `workloads.json`
- `autoresearch_seed.json`
- `backend_matrix.json`
- `experiment_results.json`
- `simulator_error.json`
- `open_problems.json`

The bundle uses the current verified stage registry and the default discrete variant catalog.

## Emit the measured bundle

```bash
python3 scripts/build_knobpilot_measured_bundle.py \
  --output-dir /tmp/knobpilot_measured_bundle
```

Expected outputs:

- `acceptance_report.json`
- `acceptance_report.md`
- `acceptance_report.html`
- `calibration_samples.json`
- `backend_matrix.json`
- `experiment_results.json`
- `simulator_error.json`
- `simulator_verification.json`
- `simulator_verification.html`
- `open_problems.json`
- `scored_workloads.json`
- `workload_comparisons.json`
- `autoresearch_seed.json`
- `report.md`
- `report.html`

The measured bundle parses the checked-in LiteRT and Whisper reports, fits the simulator with stage-default calibration samples plus FastVLM variant proxy observations, and scores feasible workload manifests with explicit provenance.
It also emits:

- a simulator verification report that combines analytic stage backtesting with a calibrated leave-one-out FastVLM variant holdout check
- a scheduler robustness matrix across several runtime states

## Run the full repo-side pipeline

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir /tmp/knobpilot_end_to_end
```

Expected top-level outputs:

- `default_bundle/`
- `measured_bundle/`
- `acceptance_report.json`
- `acceptance_report.md`
- `acceptance_report.html`
- `status.json`
- `status.md`

The end-to-end runner executes the default bundle, measured bundle, bounded 25-loop autoresearch ledger, and 10-minute interval schedule in one command. It reuses the same evidence-bound backend, emits a single summary status file for the complete repo-side pipeline, and writes a strict acceptance report that audits measured coverage and autoresearch evidence binding.

## Run the live-device closure

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir docs/reports/knobpilot_end_to_end_live_20260316 \
  --run-live-device
```

Expected additional outputs:

- `live_device/report.json`
- `live_device/report.md`
- `live_device/report.html`
- `live_device/logs/`

This mode keeps the measured bundle generation and autoresearch steps, then runs the selected retained workloads plus the seven expected device stage probes on the connected `SM8750` device. It fails fast on missing token streams, prompt overflow, Whisper instrumentation crashes, or adb command failures. The checked-in example lives at `docs/reports/knobpilot_end_to_end_live_20260316/`.
The live bundle now also records:

- a grounded 9-case quality suite: four VLM checks, two voice checks, and three multimodal-RAG checks
- a curated 5-case GQA slice on the FastVLM NPU path, validated with explicit first-token-normalized answer comparison
- a broader deterministic 20-case GQA study on the same FastVLM NPU path, scored with `lfm2vl_bench.eval_gqa.is_correct_gqa_answer` and gated by the measured `>= 0.55` minimum accuracy floor

## Run the repeated live-device holdout

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir docs/reports/knobpilot_end_to_end_live_holdout_20260316 \
  --run-live-device-holdout \
  --live-repeat-count 2 \
  --live-cooldown-seconds 5
```

Expected additional outputs:

- `live_device_holdout/holdout_report.json`
- `live_device_holdout/holdout_report.md`
- `live_device_holdout/runs/run_001/report.json`
- `live_device_holdout/runs/run_002/report.json`

This mode reuses the same retained workloads, stage probes, grounded quality-suite cases, curated GQA slice, and broader 20-case GQA study, but runs them multiple times in sequence with explicit cooldowns between runs. It aggregates run-level pass/fail state, workload latency ranges, stage-probe latency ranges, quality-case stability, curated-slice stability, broader-study stability, and exact output stability. The checked-in example lives at `docs/reports/knobpilot_end_to_end_live_holdout_20260316/`.

## Run the standalone broader FastVLM live-device GQA benchmark

```bash
python3 scripts/run_live_device_fastvlm_gqa_study.py \
  --output-dir docs/reports/fastvlm_live_device_gqa_benchmark_20260316 \
  --sample-n 50 \
  --minimum-accuracy 0.55
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs a larger deterministic FastVLM NPU benchmark directly on the connected `SM8750` device without invoking the full KnobPilot pipeline. It fails fast on missing dataset images, adb/device failures, or accuracy below the explicit floor. The checked-in example lives at `docs/reports/fastvlm_live_device_gqa_benchmark_20260316/` and currently measures `32/50` correct answers, `0.64` accuracy, and `157.64 ms` mean latency against the `0.55` gate.

## Run the live mixed-stream scheduler experiment

```bash
python3 scripts/run_live_scheduler_streams.py \
  --output-dir docs/reports/live_scheduler_streams_20260316
```

Expected outputs:

- `report.json`
- `report.md`
- `logs/`

This mode runs a fixed 4-step mixed stream on the connected `SM8750` device:

1. cold `multimodal_rag`
2. `vlm_one_shot` after RAG
3. `voice_assistant` after VLM
4. repeated `vlm_one_shot`

It compares four explicit policies:

- `scheduler_support_cache_aware`
- `scheduler_support_cache_oblivious`
- `scheduler_support_oblivious`
- `static_isolated_best`

Each step is manifest-faithful and sequential on device. When `--no-measure-step-oracle` is not used, the runner also measures the bounded candidate set for each step so it can compute per-step oracle choice and regret. The checked-in example lives at `docs/reports/live_scheduler_streams_20260316/` and currently shows:

- support-aware plus cache-aware now stays at `0.0 ms` measured total regret and selects the same manifest sequence as the cache-oblivious policy
- support-aware plus cache-oblivious also stays at `0.0 ms` regret; the current checked-in totals are `17210.45 ms` for cache-aware and `17542.20 ms` for cache-oblivious, but because both choose the same manifests this should be treated as run-level variance rather than a distinct policy win
- support-oblivious fails immediately by selecting `multimodal-rag-cpu` on the cold first step

The direct warm-state correction is recorded separately in `docs/reports/fastvlm_warm_state_study_20260316/`: warmed `vlm-one-shot-cpu-small` averages `5004.64 ms`, warmed `vlm-one-shot-npu-small` averages `5661.06 ms`, and CPU remains the best cold and warm manifest. That is the measured reason the corrected cache-aware scheduler no longer flips `vlm_one_shot` to `fastvlm.npu`.

## Run the VLM true-reset stream study

```bash
python3 scripts/run_live_scheduler_streams.py \
  --scenario vlm_reset_cold \
  --output-dir docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_20260316
```

This scenario now does two things together:

- clears the scheduler's tracked hot-stage state before every VLM step
- deletes the known FastVLM runtime cache artifacts on device before every measured VLM execution

The checked-in examples live at `docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_20260316/`, `docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/`, and `docs/reports/live_scheduler_streams_vlm_reset_cold_true_reset_holdout_20260316/` and currently show:

- `scheduler_support_cache_aware` fails immediately on `step-001-vlm-cold` with an explicit `rc=139` `Segmentation fault` on `vlm-one-shot-cpu-small`
- the rerun completes for all four policies, but later-step oracles still tend to flip toward `vlm-one-shot-npu-small`
- the best completing policy in the first run is `scheduler_support_cache_oblivious` at `17049.5222 ms` total latency and `252.0534 ms` total regret
- the best policy in the rerun is `scheduler_support_cache_aware` at `17061.422 ms` total latency and `382.9521 ms` total regret
- the 3-run holdout reports `scheduler_support_cache_aware` at `3/3` passes but `8/9` oracle flips, and `scheduler_support_cache_oblivious` at `2/3` passes with one explicit `rc=139` failure on `step-002-vlm-reset`

This is a bounded reset-state study, not a claim of universal cold-start failure. It shows that deleting the known FastVLM runtime cache artifacts is enough to preserve the intermittent CPU-manifest instability signal on the retained VLM stream, and that reset-heavy execution can also change the per-step oracle ranking toward the NPU manifest.

## Run the direct FastVLM reset-state study

```bash
python3 scripts/run_live_device_fastvlm_reset_state_study.py \
  --output-dir docs/reports/fastvlm_reset_state_study_20260316 \
  --repeat-count 5 \
  --cooldown-seconds 5
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode isolates the two retained VLM manifests, `vlm-one-shot-cpu-small` and `vlm-one-shot-npu-small`, outside the stream runner. Before every measured run it deletes the known FastVLM runtime cache artifacts on device by passing `runtime_reset_stage_ids=("fastvlm.cpu", "fastvlm.npu")` into the manifest pipeline. The script records pass/fail count, crash count, semantic-pass state, and mean latency per manifest instead of aborting on the first failure.

The checked-in example lives at `docs/reports/fastvlm_reset_state_study_20260316/` and currently shows:

- both retained manifests pass `5/5` repeated true-reset runs
- `vlm-one-shot-npu-small` is the best reset manifest, but only marginally, at `5637.01 ms` versus `5640.61 ms` for CPU
- both manifests keep semantic validation green on every repeated true-reset run

This is a useful negative result. It means the stronger oracle shift seen in the true-reset stream holdout is not reproduced as a large isolated reset-speed win in a direct paired benchmark, so the remaining paper gap is a stream-level interaction rather than a simple isolated reset-latency rule.

## Run the exhaustive KnobPilot knob sweep

```bash
python3 scripts/run_knobpilot_knob_sweep.py \
  --output-dir docs/reports/knobpilot_knob_sweep_20260316
```

Expected outputs:

- `summary.json`
- `surface.csv`
- `report.md`
- `report.html`

This mode exhaustively enumerates the currently feasible discrete knob combinations across the verified stage registry and variant catalog, then scores them under the current runtime-state scenarios using the calibrated simulator. The checked-in example lives at `docs/reports/knobpilot_knob_sweep_20260316/` and evaluates `96,048` manifest/scenario rows across `4` runtime states.

## Run the measured Gemma270 CPU thread sweep

```bash
python3 scripts/run_live_device_cpu_thread_sweep.py \
  --output-dir docs/reports/gemma270_cpu_thread_sweep_20260316 \
  --thread-counts 1,2,4,8
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs the already-verified `gemma270.cpu` LiteRT-LM lane on the connected device while varying `--num_cpu_threads`. It fails fast if any thread count produces invalid exact-output behavior. The checked-in example lives at `docs/reports/gemma270_cpu_thread_sweep_20260316/` and currently measures `823.44 ms` at `1` thread versus `702.89 ms` at `8` threads, a real `1.172x` speedup.

## Run the measured Gemma270 CPU cache sweep

```bash
python3 scripts/run_live_device_gemma270_cpu_cache_sweep.py \
  --output-dir docs/reports/gemma270_cpu_cache_sweep_20260316
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs the already-verified `gemma270.cpu` LiteRT-LM lane on the connected device in three explicit cache states: `nocache`, `cold_cache`, and `warm_cache`. It fails fast unless the cold run emits XNNPACK cache-build markers and the warm run emits XNNPACK cache-load markers. The checked-in example lives at `docs/reports/gemma270_cpu_cache_sweep_20260316/` and currently shows:

- `nocache`: `1546.9585 ms`
- `cold_cache`: `1028.8265 ms`
- `warm_cache`: `749.7235 ms`

That is a measured `2.063x` warm-cache speedup over `nocache` and `1.372x` warm-cache speedup over `cold_cache`.

## Run the hardware profile sweep

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json
```

Expected outputs:

- `summary.json`
- `surface.csv`
- `report.json`
- `report.md`
- `report.html`

This mode composes the full exhaustive manifest surface with explicit hardware profiles. The current checked-in profiles include:

- measured CPU thread profiles derived from the live `gemma270.cpu` sweep
- doc-modeled cache-hot profiles
- doc-modeled zero-copy / lower-transfer profiles
- doc-modeled Qualcomm HTP sustained-high-performance and balanced profiles

The checked-in example lives at `docs/reports/knobpilot_hardware_profile_sweep_20260316/` and evaluates `480,240` rows across the same `4` runtime states.

## Run the measured Gemma270 NPU HTP sweep

```bash
python3 scripts/run_live_device_gemma270_npu_htp_sweep.py \
  --output-dir docs/reports/gemma270_npu_htp_full_sweep_20260316 \
  --modes default,sustained_high_performance,burst,high_performance,power_saver,low_power_saver,high_power_saver,low_balanced,balanced,extreme_power_saver \
  --baseline-mode burst
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs the already-verified `gemma270.npu` hybrid LiteRT-LM lane on the connected device while varying the public Qualcomm HTP performance mode surface. It fails fast if any mode produces invalid exact-output behavior. The checked-in example lives at `docs/reports/gemma270_npu_htp_full_sweep_20260316/` and currently shows:

- `burst`: `52.74 ms`
- `high_performance`: `63.07 ms`
- `sustained_high_performance`: `64.50 ms`
- `balanced`: `88.12 ms`
- `default`: `316.53 ms`

On this measured Gemma270 NPU lane, `burst` is about `6.00x` faster than `default`, `1.67x` faster than `balanced`, and `1.22x` faster than `sustained_high_performance`.

## Run the measured Gemma270 NPU VTCM sweep

```bash
python3 scripts/run_live_device_gemma270_npu_vtcm_sweep.py \
  --output-dir docs/reports/gemma270_npu_vtcm_sweep_20260316 \
  --vtcm-sizes-mb 0,2,4,8 \
  --baseline-vtcm-size-mb 0
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs the already-verified `gemma270.npu` hybrid LiteRT-LM lane on the connected device while varying the public Qualcomm VTCM-size surface. It fails fast if any setting produces invalid exact-output behavior. The checked-in example lives at `docs/reports/gemma270_npu_vtcm_sweep_20260316/` and currently shows:

- `8 MB`: `49.656 ms`
- `2 MB`: `50.23 ms`
- `4 MB`: `51.908 ms`
- `0 MB`: `54.309 ms`

On this measured Gemma270 NPU lane, `8 MB` is about `1.094x` faster than the `0 MB` baseline.

## Run the measured Gemma270 NPU helper-cache sweep

```bash
python3 scripts/run_live_device_gemma270_npu_cache_sweep.py \
  --output-dir docs/reports/gemma270_npu_cache_sweep_20260316
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs the already-verified `gemma270.npu` hybrid LiteRT-LM lane on the connected device in three explicit cache states: `nocache`, `cold_cache`, and `warm_cache`. The important detail is that the main Gemma transformer is still a precompiled Qualcomm NPU bundle, so the measured cache effect comes from the CPU helper subgraphs only. The sweep fails fast unless the cold run builds helper cache files and the warm run loads them.

The checked-in example lives at `docs/reports/gemma270_npu_cache_sweep_20260316/` and currently shows:

- `nocache`: `51.589 ms`
- `cold_cache`: `54.065 ms`
- `warm_cache`: `52.191 ms`

The structural fix is the important result here:

- cold run builds `gemma3-270m-it-q8.qualcomm.sm8750.litertlm.tf_lite_aux.xnnpack_cache`
- cold run builds `gemma3-270m-it-q8.qualcomm.sm8750.litertlm.tf_lite_embedder.xnnpack_cache`
- warm run loads both helper caches successfully

The measured speed effect is intentionally reported as small, `1.036x` warm versus cold, because only the CPU helper subgraphs benefit.

## Run the measured Gemma270 NPU HVX sweep

```bash
python3 scripts/run_live_device_gemma270_npu_hvx_sweep.py \
  --output-dir docs/reports/gemma270_npu_hvx_sweep_20260316 \
  --num-hvx-threads 0,1,2,4 \
  --baseline-num-hvx-threads 0
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs the already-verified `gemma270.npu` hybrid LiteRT-LM lane on the connected device while varying the public Qualcomm HVX-thread surface. It fails fast if any setting produces invalid exact-output behavior. The checked-in example lives at `docs/reports/gemma270_npu_hvx_sweep_20260316/` and currently shows:

- `2`: `51.324 ms`
- `0`: `51.390 ms`
- `4`: `53.508 ms`
- `1`: `54.066 ms`

On this measured Gemma270 NPU lane, `2` threads is only about `1.0013x` faster than the `0` baseline. The important conclusion is negative: HVX-thread tuning is effectively flat for the retained single-model lane and does not deserve scheduler preference today.

## Run the measured Gemma270 NPU graph-priority sweep

```bash
python3 scripts/run_live_device_gemma270_npu_graph_priority_sweep.py \
  --output-dir docs/reports/gemma270_npu_graph_priority_sweep_20260316 \
  --graph-priorities default,low,normal,normal_high,high \
  --baseline-graph-priority default
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs the already-verified `gemma270.npu` hybrid LiteRT-LM lane on the connected device while varying the public Qualcomm graph-priority surface. It fails fast if any setting produces invalid exact-output behavior. The checked-in example lives at `docs/reports/gemma270_npu_graph_priority_sweep_20260316/` and currently shows:

- `default`: `49.498 ms`
- `normal_high`: `52.329 ms`
- `low`: `52.399 ms`
- `high`: `53.108 ms`
- `normal`: `55.205 ms`

On this measured Gemma270 NPU lane, `default` remains fastest and every non-default priority is slower. That matches the repo/docs expectation that graph priority is mainly useful for multi-graph contention, not isolated single-model latency.

## Run the measured-HTP hardware profile sweep

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json \
  --npu-htp-sweep-report docs/reports/gemma270_npu_htp_full_sweep_20260316/report.json
```

Expected outputs:

- `summary.json`
- `surface.csv`
- `report.json`
- `report.md`
- `report.html`

This is the memory-safe streaming version of the hardware profile sweep. It composes the full exhaustive manifest surface with:

- measured CPU thread profiles derived from the live `gemma270.cpu` sweep
- measured NPU HTP profiles derived from the live `gemma270.npu` HTP sweep
- doc-modeled cache-hot profiles
- doc-modeled zero-copy / lower-transfer profiles
- the earlier doc-modeled Qualcomm HTP profiles for comparison

The checked-in measured-HTP example lives at `docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/` and evaluates `1,344,672` rows across the same `4` runtime states without materializing the full expanded surface in host memory.

## Run the measured-VTCM hardware profile sweep

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json \
  --npu-htp-sweep-report docs/reports/gemma270_npu_htp_full_sweep_20260316/report.json \
  --npu-vtcm-sweep-report docs/reports/gemma270_npu_vtcm_sweep_20260316/report.json
```

Expected outputs:

- `summary.json`
- `surface.csv`
- `report.json`
- `report.md`
- `report.html`

This is the same memory-safe streaming hardware-profile sweep with one more measured NPU surface added:

- measured CPU thread profiles derived from the live `gemma270.cpu` sweep
- measured NPU HTP profiles derived from the live `gemma270.npu` HTP sweep
- measured NPU VTCM profiles derived from the live `gemma270.npu` VTCM sweep
- doc-modeled cache-hot profiles
- doc-modeled zero-copy / lower-transfer profiles
- the earlier doc-modeled Qualcomm HTP profiles for comparison

The checked-in measured-VTCM example lives at `docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316/` and evaluates `768,384` rows across the same `4` runtime states without materializing the full expanded surface in host memory. After the corrected cold-start FastVLM calibration, the measured VTCM addition no longer changes the nominal mixed-workload winner set: all three retained workloads still prefer `doc_modeled_cache_hot` in the nominal runtime scenario.

## Run the measured-HVX hardware profile sweep

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_measured_hvx_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json \
  --npu-htp-sweep-report docs/reports/gemma270_npu_htp_full_sweep_20260316/report.json \
  --npu-vtcm-sweep-report docs/reports/gemma270_npu_vtcm_sweep_20260316/report.json \
  --npu-hvx-sweep-report docs/reports/gemma270_npu_hvx_sweep_20260316/report.json
```

Expected outputs:

- `summary.json`
- `surface.csv`
- `report.json`
- `report.md`
- `report.html`

This extends the same memory-safe streaming hardware-profile sweep with the measured HVX surface. The checked-in measured-HVX example lives at `docs/reports/knobpilot_hardware_profile_sweep_measured_hvx_20260316/` and evaluates `768,384` rows across the same `4` runtime states. In the current evidence set, adding measured HVX profiles does not change any nominal workload winner relative to the measured-VTCM surface:

- `vlm_one_shot`: still `doc_modeled_cache_hot`
- `voice_assistant`: still `doc_modeled_cache_hot`
- `multimodal_rag`: still `doc_modeled_cache_hot`

## Run the measured-cache hardware profile sweep

```bash
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json \
  --npu-htp-sweep-report docs/reports/gemma270_npu_htp_full_sweep_20260316/report.json \
  --npu-vtcm-sweep-report docs/reports/gemma270_npu_vtcm_sweep_20260316/report.json \
  --npu-hvx-sweep-report docs/reports/gemma270_npu_hvx_sweep_20260316/report.json \
  --cpu-cache-sweep-report docs/reports/gemma270_cpu_cache_sweep_20260316/report.json \
  --npu-cache-sweep-report docs/reports/gemma270_npu_cache_sweep_20260316/report.json
```

This extends the same memory-safe streaming hardware-profile sweep with measured CPU and NPU cache-state profiles. The checked-in measured-cache example lives at `docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316/` and evaluates `864,432` rows across the same `4` runtime states.

In the current evidence set, the best-profile winners are:

- `vlm_one_shot`: `measured_cpu_cache_warm`
- `voice_assistant`: `measured_cpu_cache_warm`
- `multimodal_rag`: `measured_cpu_cache_warm`

That is the current scheduler-level cache result: once real CPU cache evidence is added and the FastVLM cold-start path is calibrated correctly, cache warmth becomes the strongest nominal hardware-level lever in the checked-in profile sweep for all three retained workloads.

## Run the measured Gemma270 NPU HTP+VTCM combo sweep

```bash
python3 scripts/run_live_device_gemma270_npu_combo_sweep.py \
  --output-dir docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316
```

Expected outputs:

- `report.json`
- `report.md`
- `report.html`
- `logs/`

This mode runs a bounded `HTP performance mode × VTCM size` cross-product on the already-verified `gemma270.npu` hybrid LiteRT-LM lane. The checked-in example lives at `docs/reports/gemma270_npu_htp_vtcm_combo_sweep_20260316/` and currently shows:

- best combination: `burst + 0 MB`
- best latency: `49.459 ms`
- baseline combination: `default + 0 MB`
- speedup vs baseline: `6.302x`

The negative systems result here is important: the individually best HTP and VTCM settings do not stack into a new winner on this lane. In the current bounded cross-product, `burst + 0 MB` is slightly faster than `burst + 8 MB`.

## Run the bounded autoresearch loop

The autoresearch controller requires an explicit JSON backend command. It does not guess or silently degrade.

```bash
python3 scripts/run_knobpilot_autoresearch.py \
  --current-claim "We build a support-aware heterogeneous runtime for multimodal agent pipelines on LiteRT/QNN." \
  --architecture-summary "KnobPilot-Edge control-plane foundation." \
  --backend-matrix-json /tmp/knobpilot_bundle/backend_matrix.json \
  --experiment-results-json /tmp/knobpilot_bundle/experiment_results.json \
  --simulator-error-json /tmp/knobpilot_bundle/simulator_error.json \
  --open-problems-json /tmp/knobpilot_bundle/open_problems.json \
  --output-json /tmp/knobpilot_bundle/autoresearch_ledger.json \
  --runner-cmd python3 path/to/json_backend.py \
  --min-loops 25 \
  --max-loops 25
```

For the repo-seeded measured run:

```bash
python3 scripts/run_knobpilot_autoresearch.py \
  --current-claim "We build a support-aware heterogeneous runtime for multimodal agent pipelines on LiteRT/QNN, using measured stage-lane evidence plus a calibrated simulator to optimize placement and knob choices under strict support constraints." \
  --architecture-summary "Measured KnobPilot-Edge bundle generated from verified CPU/NPU/GPU reports, WhisperKit logs, and FastVLM budget/controller studies." \
  --backend-matrix-json /tmp/knobpilot_measured_bundle/backend_matrix.json \
  --experiment-results-json /tmp/knobpilot_measured_bundle/experiment_results.json \
  --simulator-error-json /tmp/knobpilot_measured_bundle/simulator_error.json \
  --open-problems-json /tmp/knobpilot_measured_bundle/open_problems.json \
  --output-json /tmp/knobpilot_measured_bundle/autoresearch_ledger.json \
  --runner-cmd python3 scripts/repo_seeded_autoresearch_backend.py \
  --min-loops 25 \
  --max-loops 25
```

Notes:

- `--runner-cmd` must point to a command that reads one JSON request from stdin and writes one JSON response to stdout.
- `--runner-cmd` accepts either split tokens like `python3 scripts/repo_seeded_autoresearch_backend.py` or a single shell-style string with the same content.
- The controller rotates through the six research roles defined in `MAINPLAN.md`.
- The controller guarantees at least `25` loop records.
- The repo-seeded backend remains evidence-bound and now has enough measured repo artifacts to keep all `25` loops evidence-backed in the current bundle.
- If future evidence coverage drops below the configured loop budget, the controller still shifts to `measurement_required` instead of inventing wins.

## Run the 10-minute interval schedule

```bash
python3 scripts/run_knobpilot_interval_autoresearch.py \
  --seed-json /tmp/knobpilot_measured_bundle/autoresearch_seed.json \
  --output-json /tmp/knobpilot_measured_bundle/autoresearch_interval_schedule.json \
  --runner-cmd python3 scripts/repo_seeded_autoresearch_backend.py \
  --interval-minutes 10 \
  --time-mode simulate \
  --min-loops 25 \
  --max-loops 25 \
  --start-time 2026-03-16T10:00:00+05:30
```

Notes:

- `simulate` generates an explicit 10-minute schedule without sleeping for 250 minutes on the host.
- `sleep` is available if you want the loop to actually wait between intervals.
- The generated schedule keeps the same evidence-bound backend and preserves the `measurement_required` transition when the loop runs out of new measured signals.

## Verification commands

Foundation unit tests:

```bash
python3 -m unittest discover -s tests -v
```

Existing repo script tests:

```bash
python3 -m unittest discover -s scripts/tests -v
```

Standalone benchmark verification:

```bash
python3 scripts/run_live_device_fastvlm_gqa_study.py \
  --output-dir docs/reports/fastvlm_live_device_gqa_benchmark_20260316 \
  --sample-n 50 \
  --minimum-accuracy 0.55
python3 scripts/run_knobpilot_knob_sweep.py \
  --output-dir docs/reports/knobpilot_knob_sweep_20260316
python3 scripts/run_live_device_cpu_thread_sweep.py \
  --output-dir docs/reports/gemma270_cpu_thread_sweep_20260316 \
  --thread-counts 1,2,4,8
python3 scripts/run_knobpilot_hardware_profile_sweep.py \
  --output-dir docs/reports/knobpilot_hardware_profile_sweep_20260316 \
  --cpu-thread-sweep-report docs/reports/gemma270_cpu_thread_sweep_20260316/report.json
```
