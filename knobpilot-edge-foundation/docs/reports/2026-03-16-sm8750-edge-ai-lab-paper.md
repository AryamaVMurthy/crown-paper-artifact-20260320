# SM8750 Edge AI Lab: End-to-End Bring-Up, Runtime Optimization, and KnobPilot Evaluation

Date: `2026-03-16`

Primary device:
- Qualcomm QIDK `SM8750`
- connected adb target: `b360f38e`

Primary repository artifact base:
- [verified_backend_matrix_20260315.md](verified_backend_matrix_20260315.md)
- [litert_matrix_20260315_status_workspace.md](litert_matrix_20260315_status_workspace.md)
- [stt_matrix_20260315_workspace.md](stt_matrix_20260315_workspace.md)
- [2026-03-08-cases-fastvlm-progress.md](2026-03-08-cases-fastvlm-progress.md)
- [2026-03-08-fastvlm-budget-sweep.md](2026-03-08-fastvlm-budget-sweep.md)
- [2026-03-08-fastvlm-intelligent-pruning.md](2026-03-08-fastvlm-intelligent-pruning.md)
- [2026-03-08-fastvlm-overlap-blocker.md](2026-03-08-fastvlm-overlap-blocker.md)
- [2026-03-09-fastvlm-gqa-short-answer-results.md](2026-03-09-fastvlm-gqa-short-answer-results.md)
- [knobpilot_measured_bundle_20260316/report.md](knobpilot_measured_bundle_20260316/report.md)
- [knobpilot_measured_bundle_20260316/acceptance_report.md](knobpilot_measured_bundle_20260316/acceptance_report.md)
- [knobpilot_end_to_end_live_20260316/live_device/report.md](knobpilot_end_to_end_live_20260316/live_device/report.md)
- [knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md](knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md)
- [fastvlm_live_device_gqa_benchmark_20260316/report.md](fastvlm_live_device_gqa_benchmark_20260316/report.md)
- [knobpilot_foundation_status_20260316.md](knobpilot_foundation_status_20260316.md)

## Abstract

This document consolidates the full `SM8750` edge-AI effort captured in this repository, from the earliest FastVLM runtime experiments on `2026-03-08` through the verified LiteRT and Whisper bring-up on `2026-03-15`, and the KnobPilot measured, live-device, repeated-holdout, and broader GQA benchmark closures on `2026-03-16`. The work has four concrete outcomes. First, it establishes truthful on-device backend qualification for `FastVLM-0.5B`, `Gemma3-1B-IT`, `gemma-3-270m-it`, `embeddinggemma-300m`, and Whisper Tiny STT, with explicit caveats where only hybrid NPU execution is valid or where GPU remains broken. Second, it implements and validates prompt-conditioned post-projection visual token pruning for FastVLM, showing a `63.9%` TTFT reduction at budget `96` versus budget `256` while keeping captions semantically correct on the repo image set. Third, it builds a support-aware KnobPilot control plane with measured calibration data, a calibrated FastVLM variant holdout, explicit workload comparisons, and bounded `25`-loop autoresearch. Fourth, it closes the loop with real live-device workload validation, a repeated holdout, and standalone FastVLM GQA benchmarks up to `50` cases. The repo does not claim full `CPU + GPU + NPU` parity for any single model, does not claim a large-scale dataset sweep, and does not hide broken GPU paths or unsupported configurations.

## 1. Scope, Ground Rules, and Acceptance Criteria

This repository follows three strict rules throughout the recorded work:

1. No silent fallback. If a lane uses fallback at all, it must be explicit, logged, and user-visible.
2. Hybrid acceptance is allowed only when the main computation path actually runs on the requested accelerator.
3. No success claim is accepted without measured logs, generated reports, or explicit acceptance artifacts.

That leads to the following acceptance interpretation for this project:

- `CPU PASS` means the full workload or stage executed on CPU and produced valid output.
- `NPU PASS (hybrid)` means the primary transformer, encoder, or model core ran on Qualcomm NPU/HTP, while unsupported helper pieces ran on CPU.
- `GPU FAIL` is recorded as failure even if the runtime initializes, when logits become `NaN`, outputs become invalid, or the device destabilizes.
- Live-device workload validation is distinct from the measured bundle. The measured bundle composes calibrated stage evidence; the live-device bundles rerun selected workloads and stage probes on the real device.

## 2. Device, Software, and Artifact Context

Table 1 summarizes the execution environment captured in the checked-in artifacts.

| Category | Value |
| --- | --- |
| Device | Qualcomm QIDK `SM8750` |
| adb target | `b360f38e` |
| Main runtime family | LiteRT + LiteRT-LM |
| STT runtime | WhisperKit Android with CPU and QNN/HTP-backed NPU paths |
| NPU runtime bundle | QAIRT / QNN `2.43.0` used for the verified Gemma NPU lane, as recorded in [litert_matrix_20260315_status_workspace.md](litert_matrix_20260315_status_workspace.md) |
| Measurement dates | `2026-03-08` through `2026-03-16` |
| Main verified report surfaces | backend matrix, LiteRT status workspace, STT matrix, KnobPilot measured bundle, live-device closure, holdout closure, standalone FastVLM GQA benchmark |

The project has two distinct layers:

- a model/runtime bring-up layer for LiteRT, LiteRT-LM, and Whisper
- a control-plane layer called KnobPilot-Edge for stage selection, discrete variants, simulator-backed scheduling, and bounded autoresearch

Figure 1 shows the high-level project arc.

```mermaid
flowchart TD
    A[FastVLM runtime experiments\n2026-03-08] --> B[Budget sweep and adaptive pruning]
    B --> C[GQA short-answer evaluation\n2026-03-09]
    C --> D[LiteRT backend qualification\n2026-03-15]
    D --> E[Whisper STT CPU/NPU bring-up\n2026-03-15]
    E --> F[KnobPilot measured bundle\n2026-03-16]
    F --> G[Live-device closure]
    G --> H[Repeated holdout]
    H --> I[Standalone 50-case FastVLM GQA benchmark]
```

## 3. Historical FastVLM Runtime Experiments

The earliest part of the repository focused on turning FastVLM into a measurable, controllable, and honest on-device runtime path instead of a one-off demo. The anchor reports are [2026-03-08-cases-fastvlm-progress.md](2026-03-08-cases-fastvlm-progress.md), [2026-03-08-fastvlm-budget-sweep.md](2026-03-08-fastvlm-budget-sweep.md), [2026-03-08-fastvlm-intelligent-pruning.md](2026-03-08-fastvlm-intelligent-pruning.md), [2026-03-08-fastvlm-overlap-blocker.md](2026-03-08-fastvlm-overlap-blocker.md), and [2026-03-09-fastvlm-gqa-short-answer-results.md](2026-03-09-fastvlm-gqa-short-answer-results.md).

### 3.1 Prompt-Conditioned Post-Projection Visual Token Pruning

The runtime introduced two new control surfaces:

- `max_visual_tokens`
- `visual_token_pruning_strategy`

The working intelligent strategy is `prompt_conditioned_v1`. Per [2026-03-08-cases-fastvlm-progress.md](2026-03-08-cases-fastvlm-progress.md), pruning happens after the vision adapter output and before multimodal prefill consumes the image token placeholders. Logs expose:

- applied budget
- strategy
- mean prompt similarity
- mean salience
- selected token index summary

The implementation touched FastVLM executor/runtime surfaces under:

- `third_party/litert-lm/runtime/util/executor_data_util.*`
- `third_party/litert-lm/runtime/core/session_basic.cc`
- `third_party/litert-lm/runtime/framework/resource_management/execution_manager.cc`
- `third_party/litert-lm/runtime/engine/*settings*`
- `third_party/litert-lm/runtime/engine/litert_lm_advanced_main.cc`

Figure 2 shows the intended data path.

```mermaid
flowchart LR
    I[Image] --> VE[Vision encoder]
    VE --> VA[Vision adapter]
    VA --> P[Post-projection pruning]
    Q[Prompt tokens] --> S[Prompt-conditioned scorer]
    S --> P
    P --> MM[Multimodal prefill]
    MM --> D[Decode]
```

### 3.2 Deterministic Benchmark and Observability Harness

The historical FastVLM effort did not only modify runtime code; it also created a reproducible harness. The main scripts named in [2026-03-08-cases-fastvlm-progress.md](2026-03-08-cases-fastvlm-progress.md) are:

- `scripts/fastvlm_cases_benchmark.py`
- `scripts/fastvlm_budget_controller.py`
- `scripts/fastvlm_decode_profiles.py`
- `scripts/fastvlm_partition_plan.py`

The harness outputs:

- CSV
- JSON
- HTML
- preserved raw runner stdout/stderr
- raw device log path per run

This observability layer matters because nearly every later paper claim depends on these structured artifacts rather than on terminal-only observation.

### 3.3 Fixed-Budget Sweep

The first large FastVLM benchmark established a concrete latency-vs-budget relationship on device. The command and artifact set are documented in [2026-03-08-fastvlm-budget-sweep.md](2026-03-08-fastvlm-budget-sweep.md).

Table 2 reproduces the median results by budget.

| Visual token budget | TTFT ms | Prefill latency us | Prefill tok/s | Decode tok/s |
| --- | ---: | ---: | ---: | ---: |
| 96 | 101.029 | 90,218 | 1418.79 | 93.6998 |
| 128 | 190.511 | 179,875 | 1423.21 | 95.0221 |
| 160 | 189.917 | 179,515 | 1426.06 | 92.8665 |
| 192 | 190.882 | 180,050 | 1421.83 | 93.0103 |
| 224 | 190.756 | 180,041 | 1421.90 | 93.7583 |
| 256 | 280.211 | 269,592 | 1424.37 | 94.0174 |

Key findings from the report:

- budget `96` versus budget `256` reduced median TTFT by `63.9%`
- the gain came from smaller prefill work, not faster decode
- budgets `128` through `224` all collapsed into the same prefill bucket
- the prefill buckets were discrete:
  - `96 -> 128` prefill tokens
  - `128,160,192,224 -> 256` prefill tokens
  - `256 -> 384` prefill tokens

The report also includes a manual sanity check that captions remained semantically correct across the repo image set:

- `person.jpeg`
- `download.jpeg`
- `images.jpeg`

### 3.4 Adaptive Intelligent Pruning

The adaptive controller added a discrete policy over `{96,160,256}` according to queue depth, queued-image count, recent prefill latency, recent decode latency, and answer mode. The canonical results are in [2026-03-08-fastvlm-intelligent-pruning.md](2026-03-08-fastvlm-intelligent-pruning.md).

The adaptive run selected:

- `download.jpeg -> 160`
- `images.jpeg -> 96`
- `person.jpeg -> 160`

Measured adaptive snapshot:

| Budget | TTFT ms | Prefill tok/s | Decode tok/s |
| --- | ---: | ---: | ---: |
| 96 | 98.177 | 1455.72 | 98.1703 |
| 160 | 189.316 | 1429.625 | 97.8827 |

The key observation is not only that the controller worked, but that it chose the best measured low-latency bucket exactly when the recent prefill window exceeded the decode window.

### 3.5 Honest Overlap Analysis

One of the intended paper directions was honest CPU-decode / NPU-prefill overlap. The repository explicitly records that this is blocked in [2026-03-08-fastvlm-overlap-blocker.md](2026-03-08-fastvlm-overlap-blocker.md).

The blocker is structural, not scheduling-only:

- the advanced resource-managed path shares one LLM executor
- that executor is protected by a mutex
- the execution manager queues through a single worker by default

Therefore, the repo records the truthful answer:

- no, the current advanced FastVLM runtime cannot overlap CPU decode for request `N` with NPU prefill for request `N+1` on one shared engine/session manager

The report also defines the required MVP direction:

- separate execution pools
- explicit prompt/token/visual embedding handoff
- explicit KV cache ownership and layout contract

### 3.6 FastVLM GQA Short-Answer Evaluation

The next step was task-level evaluation under a structured short-answer contract. The key report is [2026-03-09-fastvlm-gqa-short-answer-results.md](2026-03-09-fastvlm-gqa-short-answer-results.md).

Table 3 summarizes the reported GQA results.

| Configuration | Samples | Accuracy | Mean TTFT s | Notes |
| --- | ---: | ---: | ---: | --- |
| Earlier unconstrained short-answer run, budget 96 | 500 | 0.062 | not highlighted in report | baseline contract before structured `Answer:` forcing |
| Structured `Answer:` contract, budget 96 | 500 | 0.31 | 0.1761 | best validated operating point |
| Budget 160 pilot | 104 | 0.2885 | 0.1921 | stopped early because it trailed the `96` result |
| Budget 256 pilot | 50 | 0.32 | 0.2858 | some quality recovery, much worse TTFT |

This established a central systems result for the repo:

- output-contract design mattered substantially
- budget `96` remained the best validated edge-deployment point because it had the strongest completed sample count and lower TTFT

## 4. LiteRT Model Bring-Up and Backend Qualification

The repository then moved from single-model FastVLM work to multi-model qualification on `SM8750`. The key sources are [verified_backend_matrix_20260315.md](verified_backend_matrix_20260315.md) and [litert_matrix_20260315_status_workspace.md](litert_matrix_20260315_status_workspace.md).

Table 4 reproduces the verified backend matrix.

| Model / pipeline | CPU | GPU | NPU | Notes |
| --- | --- | --- | --- | --- |
| `FastVLM-0.5B` | PASS | FAIL | PASS | End-to-end VLM works on CPU and NPU; GPU decode logits invalid |
| `Gemma3-1B-IT` | PASS with caveat | FAIL | PASS (hybrid) | CPU executes but exact-output prompts are unreliable; NPU main transformer works with helper pieces on CPU |
| `gemma-3-270m-it` | PASS | BLOCKED | PASS (hybrid) | CPU and hybrid NPU pass; generic/public LiteRT bundles were gated, so a hostcompiled path was built locally |
| `embeddinggemma-300m` retrieval | PASS | PASS | FAIL | Retrieval pipeline valid on CPU and GPU only |
| Whisper Tiny STT | PASS | n/a | PASS (hybrid) | CPU and NPU instrumented passes on Android |

### 4.1 FastVLM Bring-Up

From [litert_matrix_20260315_status_workspace.md](litert_matrix_20260315_status_workspace.md):

CPU:
- output: `A man sits on a bench, his hand to his mouth, lost in thought.`
- peak private footprint: `1585.83 MB`
- max resident footprint: `1623.89 MB`
- host wall time: `4.65 s`

NPU:
- output: `A man sits alone on a bench, in thought, with a bare tree and a clear blue sky in the background.`
- prefill latency: `269481 us`
- prefill throughput: `1424.96 tok/s`
- decode latency: `278135 us`
- decode throughput: `93.48 tok/s`

This means FastVLM is the cleanest multimodal LiteRT lane in the repository on `CPU` and `NPU`.

### 4.2 Gemma3-1B-IT Bring-Up

Gemma `3 1B IT` is more nuanced.

CPU benchmark lane:
- executor init: `1687.94 ms`
- TTFT: `0.26 s`
- prefill: `244.557343 ms` for `64` tokens
- prefill throughput: `261.70 tok/s`
- decode: `619.093437 ms` for `32` tokens
- decode throughput: `51.69 tok/s`
- peak private footprint: `1840.7 MB`
- max resident footprint: `1884.88 MB`

But the CPU lane is explicitly not semantically clean enough for strict qualification:

- `Reply exactly with OK` passes
- `Output only the digit 4` passes in one control lane
- `Reply with exactly one character: 4` can return blank
- `2+2` returned `6`

The NPU lane is a verified hybrid pass:

- main transformer on Qualcomm NPU
- `TF_LITE_AUX` on CPU/XNNPACK
- `TF_LITE_EMBEDDER` on CPU/XNNPACK
- `LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1`

Measured NPU hybrid numbers:
- prefill latency: `20844 us`
- prefill throughput: `6140.86 tok/s`
- decode latency: `25943 us` for `2` tokens
- decode throughput: `77.09 tok/s`
- verified output: `2+2 -> 4`

### 4.3 Small SLM `gemma-3-270m-it`

The small SLM lane is one of the most technically interesting parts of the bring-up because the public LiteRT community artifacts were gated. The repo records that the generic and Qualcomm-specific bundles still returned `403 GatedRepo`, so the working NPU path was recovered by rebuilding a hostcompiled package from the existing local generic bundle.

According to [litert_matrix_20260315_status_workspace.md](litert_matrix_20260315_status_workspace.md):

- the existing local generic `.litertlm` was unpacked
- `TF_LITE_PREFILL_DECODE` was statically quantized to `wi8/ai16`
- the transformer was host-compiled for `SM8750`
- a new hostcompiled `.litertlm` bundle was repackaged

Verification evidence in the same report:

- quantization succeeded with `3992` calibration-stat entries
- Qualcomm host compile produced a serialized model of size `558999616` bytes
- the hybrid NPU control pass produced `OK`
- the hybrid NPU factual pass produced `Tokyo`

Measured hybrid NPU snippets:
- total prefill latency: `20334 us`
- total decode latency: `31530 us`
- prefill sub-latencies: `1101 / 565 / 2201 / 15626 / 805 us`
- decode sub-latencies: `80 / 51 / 2384 / 26573 / 531 / 1889 us`

This is one of the clearest examples in the repo of a truthful hybrid NPU qualification: the main transformer is on NPU, the unsupported helper stages are moved explicitly to CPU, and the report preserves the full root-cause progression that led to the pass.

### 4.4 EmbeddingGemma Retrieval

The retrieval pipeline is the only checked-in lane with a working GPU path.

CPU:
- embed: `412.958541 ms`
- search: `8.575625 ms`
- total: `854.327343 ms`
- host wall time: `0.99 s`

GPU:
- embed: `141.445104 ms`
- search: `3.697448 ms`
- total: `2540.583749 ms`
- host wall time: `2.72 s`

That result is important because it shows that GPU is not universally unusable in the repo. The failure is concentrated in the LLM/VLM decode paths, not in every model family.

### 4.5 GPU Failure Analysis

The repository preserves GPU failures explicitly instead of smoothing them away.

For `Gemma3-1B-IT` GPU:

- decode logits were all `NaN`
- forcing float/dequantized paths did not fix the issue
- explicit OpenCL isolation still failed
- WebGPU selected `Adreno (TM) 830` on `Vulkan`, but the run produced extreme global memory pressure, with `lowmemorykiller` reporting `critical` and `super critical` pressure and thrashing above `3000%`

For `FastVLM-0.5B` GPU:

- decode logits were all `NaN`
- output collapsed to repeated punctuation

The repo’s truthful conclusion from [litert_matrix_20260315_status_workspace.md](litert_matrix_20260315_status_workspace.md) is:

- the remaining GPU issue is in the OpenCL-backed LLM decode path itself
- it is not only a sampler bug
- it is not only a prompt-formatting bug
- it is not yet safe to claim end-to-end LiteRT GPU support for the retained LLM/VLM workloads on this target

## 5. Whisper STT Bring-Up

The STT work is summarized in [stt_matrix_20260315_workspace.md](stt_matrix_20260315_workspace.md).

Table 5 reproduces the checked-in STT matrix.

| Lane | Status | Transcript | Load ms | Init ms | Transcribe ms | Execution topology |
| --- | --- | --- | ---: | ---: | ---: | --- |
| CPU | PASS | `And so my fella` | 6 | 241 | 353 | WhisperKit probes GPUv2 internally, restores, then completes on CPU/XNNPACK |
| NPU | PASS | `And so my fella` | 1 | 4354 | 321 | `mel_spectrogram` probes GPUv2, then encoder and text decoder run on QNN/HTP while helper subgraphs stay on CPU |

Critical fixes recorded by the STT report:

1. Replace network-dependent initialization with strict offline seeded bundles.
2. Fix a native crash caused by double-closing WhisperKit streaming teardown.
3. Ignore non-transcript callback events to stop transcript contamination.

The STT work matters for the control-plane story because it gives KnobPilot a second modality with both a CPU lane and a hybrid NPU lane.

## 6. KnobPilot-Edge Control Plane

The repo later generalized the device work into a stage-oriented control-plane project called KnobPilot-Edge. The main checked-in surfaces are:

- [knobpilot_measured_bundle_20260316/report.md](knobpilot_measured_bundle_20260316/report.md)
- [knobpilot_measured_bundle_20260316/acceptance_report.md](knobpilot_measured_bundle_20260316/acceptance_report.md)
- [knobpilot_end_to_end_20260316/status.md](knobpilot_end_to_end_20260316/status.md)
- [knobpilot_foundation_status_20260316.md](knobpilot_foundation_status_20260316.md)

Figure 3 shows the control-plane layout reflected by the repo structure.

```mermaid
flowchart LR
    R[Stage registry] --> V[Variant catalog]
    V --> S[Simulator]
    S --> P[Support-aware scheduler]
    P --> W[Workload manifests]
    W --> L[Live-device runner]
    W --> M[Measured bundle]
    M --> A[Acceptance audits]
    M --> AR[Autoresearch ledger]
    L --> H[Repeated holdout]
```

### 6.1 Measured Bundle Coverage and Verification

From [knobpilot_measured_bundle_20260316/report.md](knobpilot_measured_bundle_20260316/report.md) and [knobpilot_measured_bundle_20260316/acceptance_report.md](knobpilot_measured_bundle_20260316/acceptance_report.md):

- calibration samples: `16`
- FastVLM variant observations: `6`
- stage verification rows: `10`
- simulator status: `calibrated_variant_holdout`
- variant latency MAPE: `0.1744963212824348`
- variant top-3 recall: `1.0`
- measured acceptance: `15/15`

Coverage includes every retained verified stage lane:

- `embeddinggemma.cpu`
- `embeddinggemma.gpu`
- `fastvlm.cpu`
- `fastvlm.npu`
- `gemma1b.cpu`
- `gemma1b.npu`
- `gemma270.cpu`
- `gemma270.npu`
- `whisper.cpu`
- `whisper.npu`

### 6.2 Selected Workload Plans and Estimated Speedups

The measured bundle selects three retained workloads:

- `vlm_one_shot -> vlm-one-shot-cpu-small`
- `voice_assistant -> voice-assistant-hybrid-small`
- `multimodal_rag -> multimodal-rag-mixed-cpu`

Table 6 consolidates the before/after workload comparisons from the measured bundle.

| Workload | Baseline | Selected | Baseline latency ms | Selected latency ms | Speedup | Peak memory delta |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `vlm_one_shot` | `vlm-one-shot-cpu-small` | `vlm-one-shot-cpu-small` | 4847.4896 | 4847.4896 | 1.0x | unchanged |
| `voice_assistant` | `voice-assistant-cpu-small` | `voice-assistant-hybrid-small` | 1138.4262 | 680.864 | 1.672x | unchanged |
| `multimodal_rag` | `multimodal-rag-mixed-gpu` | `multimodal-rag-mixed-cpu` | 8456.618 | 6770.3615 | 1.249x | unchanged |

The comparison type for all three is recorded as:

- `calibrated_stage_composed_from_measured_lanes`

That is an important boundary. These are not fresh end-to-end reruns for the measured bundle; they are explicit stage-composed estimates from measured evidence.

Separately, the live scheduler baseline suite now closes the ranking-quality story for the bounded retained workload set on the real device. In the current checked-in baseline runs, the scheduler has `0.0 ms` regret on all three workloads:

- `vlm_one_shot`: selected `vlm-one-shot-cpu-small`, prediction error `35.78 ms`
- `voice_assistant`: selected `voice-assistant-hybrid-small`, prediction error `51.96 ms`
- `multimodal_rag`: selected `multimodal-rag-mixed-cpu`, prediction error `288.24 ms`

The next paper-critical artifact is the live mixed-stream scheduler run at [live_scheduler_streams_20260316/report.md](live_scheduler_streams_20260316/report.md). This run matters because it moves beyond isolated workload selection and tests whether cache-aware and support-aware logic still helps on a real sequence of requests. The fixed 4-step stream is:

1. cold `multimodal_rag`
2. `vlm_one_shot` after RAG
3. `voice_assistant` after VLM
4. repeated `vlm_one_shot`

An earlier stream pass exposed a real cache-aware ranking bug: the scheduler overvalued warm `fastvlm.npu` and flipped both `vlm_one_shot` steps to the NPU path. That failure triggered the direct warm-state study at [fastvlm_warm_state_study_20260316/report.md](fastvlm_warm_state_study_20260316/report.md), which measured the exact competing manifests and found:

- warmed `vlm-one-shot-cpu-small`: `5004.642251005862 ms`
- warmed `vlm-one-shot-npu-small`: `5661.060233498574 ms`
- best cold manifest: `vlm-one-shot-cpu-small`
- best warm manifest: `vlm-one-shot-cpu-small`

Those measurements were then ingested into the simulator as explicit warm-stage calibration, replacing the generic “hot stage means startup disappears” assumption. Table 6a summarizes the corrected stream result.

| Policy | Status | Total latency ms | Total regret ms | Main finding |
| --- | --- | ---: | ---: | --- |
| `scheduler_support_cache_aware` | PASS | 17210.4534 | 0.0 | Corrected warm-state model, same manifest sequence as cache-oblivious |
| `scheduler_support_cache_oblivious` | PASS | 17542.1967 | 0.0 | Same manifest sequence, slightly slower measured total |
| `static_isolated_best` | PASS | 17638.1087 | 0.0 | Same manifest sequence, slightly slower measured total |
| `scheduler_support_oblivious` | FAIL | n/a | n/a | Selects `multimodal-rag-cpu` on the cold first step and fails live |

This remains a strong bounded systems result, and it shows two important things:

- support-aware candidate filtering is necessary; dropping it causes an immediate live-device failure
- cache-aware scheduling only becomes trustworthy when warm-state effects are measured directly enough to preserve ranking quality; the old cache-aware result was wrong, and the corrected one now removes the false NPU flip

The measured stream therefore tightens the paper claim. Support-aware feasibility is already validated on-device. Cache-aware scheduling is now better grounded because the direct warm-state study corrected a real ranking mistake, but the current corrected stream does not yet show a distinct end-to-end cache-aware win beyond matching the right manifest sequence with `0.0 ms` regret.

To test whether this was a FastVLM-only phenomenon or a broader stream-level effect, the repo now also includes two voice-only live stream ablations:

- [live_scheduler_streams_voice_repeat_hot_20260316/report.md](live_scheduler_streams_voice_repeat_hot_20260316/report.md)
- [live_scheduler_streams_voice_reset_cold_20260316/report.md](live_scheduler_streams_voice_reset_cold_20260316/report.md)

Both runs use the same bounded policy set as the main mixed stream, but they isolate repeated `voice_assistant` traffic under two runtime-state regimes:

1. `voice_repeat_hot`: one cold voice request followed by two repeated requests without resetting tracked hot state
2. `voice_reset_cold`: three voice requests with explicit hot-state reset before every step

The result is another useful negative finding. In both scenarios:

- all four policies pass
- all four policies select `voice-assistant-hybrid-small` on every step
- all four policies stay at `0.0 ms` total regret

The measured totals are close enough that they should be interpreted as run-level variance rather than policy effect:

| Stream | Policy | Total latency ms | Total regret ms | Interpretation |
| --- | --- | ---: | ---: | --- |
| `voice_repeat_hot` | `scheduler_support_cache_aware` | 1995.845 | 0.0 | Hybrid remains best even with preserved warm Gemma stage |
| `voice_repeat_hot` | `scheduler_support_cache_oblivious` | 1997.514 | 0.0 | Same manifest sequence as cache-aware |
| `voice_reset_cold` | `scheduler_support_cache_aware` | 2031.384 | 0.0 | Explicit resets do not change the selected manifest |
| `voice_reset_cold` | `scheduler_support_cache_oblivious` | 2003.683 | 0.0 | Same manifest sequence as cache-aware |

This narrows the paper claim again in a constructive way. Cache state clearly matters for correcting false optimism in the simulator, but on the retained voice workload it still does not create a different best manifest under the current bounded candidate set. That is valuable because it tells the paper which cache-aware effects are real and which are not yet first-order at the manifest-selection level.

These runs also exposed an experiment-harness robustness gap: the voice stream driver could hang indefinitely inside `adb shell pm clear` during Whisper app-state reset. The repo now fails fast instead. `_reset_whisper_app_state(...)` applies an explicit timeout to both `am force-stop` and `pm clear`, writes the failure context to the log, and raises a bounded `RuntimeError` with remediation instead of leaving the live experiment stuck.

The next bounded stream study targeted repeated VLM traffic directly:

- [live_scheduler_streams_vlm_repeat_hot_20260316/report.md](live_scheduler_streams_vlm_repeat_hot_20260316/report.md)
- [live_scheduler_streams_vlm_reset_cold_20260316/report.md](live_scheduler_streams_vlm_reset_cold_20260316/report.md)
- [live_scheduler_streams_vlm_reset_cold_rerun_20260316/report.md](live_scheduler_streams_vlm_reset_cold_rerun_20260316/report.md)
- [live_scheduler_streams_vlm_reset_cold_true_reset_20260316/report.md](live_scheduler_streams_vlm_reset_cold_true_reset_20260316/report.md)
- [live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/report.md](live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/report.md)
- [fastvlm_reset_state_study_20260316/report.md](fastvlm_reset_state_study_20260316/report.md)

These runs are more informative than the voice-only study because they separate preserved-hot repeated execution from progressively stronger reset conditions while holding the chosen manifest fixed. The first two reset artifacts only clear the scheduler's tracked hot-stage set. The new `live_scheduler_streams_vlm_reset_cold_true_reset_20260316/` run goes further by deleting the known FastVLM runtime cache artifacts on device before every measured VLM execution.

In the repeated-hot stream:

- all four policies pass
- all four policies select `vlm-one-shot-cpu-small`
- all four policies stay at `0.0 ms` regret

The cache-aware policy finishes the 3-step repeated-hot stream at `15222.4368 ms`, while the cache-oblivious and static baselines land around `15937 ms` to `16155 ms`, but because every policy chooses the same manifest sequence this should still be treated as suggestive runtime-state evidence, not a pure scheduler-policy win.

The more important result appears in the reset-heavy runs. In the earlier scheduler-state-reset executions:

- the measured best manifest is still `vlm-one-shot-cpu-small`
- the selected command is the same CPU FastVLM one-shot path
- one policy experiences an explicit `rc=139` `Segmentation fault`

The failing logs terminate in the same place:

- FastVLM CPU lane enters `RunPrefillAsync`
- the engine creates a worker thread
- the process crashes with `Segmentation fault` before token emission

The two failing artifacts are:

- [live_scheduler_streams_vlm_reset_cold_20260316/.../vlm-one-shot-cpu-small_fastvlm_cpu.log](live_scheduler_streams_vlm_reset_cold_20260316/logs/scheduler_support_cache_oblivious/step-003-vlm-reset/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log)
- [live_scheduler_streams_vlm_reset_cold_rerun_20260316/.../vlm-one-shot-cpu-small_fastvlm_cpu.log](live_scheduler_streams_vlm_reset_cold_rerun_20260316/logs/scheduler_support_cache_aware/step-001-vlm-cold/oracle/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log)

This is a better paper result than a weak latency delta because it changes the interpretation of runtime state. Warm-state preservation is no longer only about matching latency more accurately. On the retained FastVLM CPU lane, repeated-hot execution remains stable, while the scheduler-state-reset stream now has explicit live-device instability evidence on the same retained manifest. That means the scheduler story can be tightened further:

- support-aware feasibility prevents obviously bad plans
- direct warm-state calibration prevents false warm-NPU flips
- preserved runtime state may also matter for avoiding unstable reset-heavy execution on retained CPU VLM paths

The true-reset runs strengthen that claim further. In [live_scheduler_streams_vlm_reset_cold_true_reset_20260316/report.md](live_scheduler_streams_vlm_reset_cold_true_reset_20260316/report.md), [live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/report.md](live_scheduler_streams_vlm_reset_cold_true_reset_rerun_20260316/report.md), and the repeated holdout [live_scheduler_streams_vlm_reset_cold_true_reset_holdout_20260316/holdout_report.md](live_scheduler_streams_vlm_reset_cold_true_reset_holdout_20260316/holdout_report.md):

- the harness deletes the known FastVLM runtime cache artifacts before every measured VLM execution
- the first run has `scheduler_support_cache_aware` fail immediately on `step-001-vlm-cold` with the same `rc=139` `Segmentation fault`
- the rerun completes for all four policies, which confirms the instability is intermittent rather than deterministic
- across both true-reset runs, later-step per-step oracles tend to flip toward `vlm-one-shot-npu-small` even though the scheduler still selects `vlm-one-shot-cpu-small`
- the best completing policy in the first run is `scheduler_support_cache_oblivious` at `17049.5222 ms` total latency with `252.0534 ms` total regret, while the rerun's best policy is `scheduler_support_cache_aware` at `17061.422 ms` with `382.9521 ms` total regret
- in the 3-run holdout, `scheduler_support_cache_aware` passes `3/3` runs but still incurs `8/9` oracle flips, while `scheduler_support_cache_oblivious` fails `1/3` runs and the per-step oracle flips to `vlm-one-shot-npu-small` on every observed reset step

The new direct paired reset benchmark narrows this claim again in a useful way. In [fastvlm_reset_state_study_20260316/report.md](fastvlm_reset_state_study_20260316/report.md), the same retained CPU and NPU manifests are run outside the stream harness with device-side cache resets forced before every execution. Both manifests pass `5/5` repeated true-reset runs, and the measured mean total latencies are nearly tied:

- `vlm-one-shot-cpu-small`: `5640.6114792014705 ms`
- `vlm-one-shot-npu-small`: `5637.013664803817 ms`

That means the stronger NPU oracle shift visible in the true-reset stream holdout is not reproduced as a large isolated reset-speed win in a direct paired benchmark. The remaining scheduler gap is therefore more specific: the current simulator and planner do not yet explain the stream-level interaction that makes reset-heavy VLM streams favor the NPU manifest more often than the isolated paired reset benchmark would suggest.

This is still a bounded claim. The paper should not say that cache-awareness universally improves stability, and it should not claim a fully root-caused cold-start failure model. It should now say that the repo has concrete live-device evidence across repeated-hot, scheduler-reset, device-side cache-reset VLM streams, and an isolated paired reset benchmark: the retained `vlm-one-shot-cpu-small` manifest stays stable under preserved-hot execution, reset-heavy stream execution can expose intermittent FastVLM CPU instability and shift the step-level oracle toward the NPU manifest, but isolated repeated true-reset execution of the retained CPU and NPU manifests is stable and nearly tied. That is a stronger systems result because it bounds the remaining weakness to stream-level state interaction rather than claiming a simple universal cold-start rule.

### 6.4 Autoresearch

The control loop includes bounded autoresearch with explicit loop accounting:

- bounded autoresearch loops: `25`
- 10-minute interval loops: `25`
- `measurement_required` loops: `0`

The runbook also records that the controller rotates through six research roles defined in `MAINPLAN.md`, uses an explicit backend command, and shifts to `measurement_required` instead of inventing wins if evidence becomes insufficient. In the checked-in measured bundle, the evidence base was sufficient to keep all `25` loops evidence-backed.

## 7. Live-Device End-to-End Validation

The control-plane story is only convincing because the repository also runs selected workloads on the real `SM8750` device. The key artifacts are:

- [knobpilot_end_to_end_live_20260316/live_device/report.md](knobpilot_end_to_end_live_20260316/live_device/report.md)
- [knobpilot_end_to_end_live_20260316/status.md](knobpilot_end_to_end_live_20260316/status.md)
- [knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md](knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md)
- [fastvlm_live_device_gqa_benchmark_20260316/report.md](fastvlm_live_device_gqa_benchmark_20260316/report.md)
- [live_scheduler_streams_20260316/report.md](live_scheduler_streams_20260316/report.md)

### 7.1 Single Live-Device Workload Run

The single live-device closure reports:

- acceptance status: `pass`
- acceptance pass count: `33`
- acceptance fail count: `0`
- live workload count: `3`
- live stage probe count: `7`
- quality case count: `9`
- curated GQA slice count: `5`
- broader GQA study count: `20`

Table 7 summarizes the three live workloads.

| Workload | Manifest | Status | Total latency ms | Output |
| --- | --- | --- | ---: | --- |
| `vlm_one_shot` | `vlm-one-shot-cpu-small` | PASS | 5114.915156998904 | `A man with short brown hair, dressed in a blue shirt and a dark suit` |
| `voice_assistant` | `voice-assistant-hybrid-small` | PASS | 662.2860000000001 | `Yes` |
| `multimodal_rag` | `multimodal-rag-mixed-cpu` | PASS | 6382.930544998834 | `NPU` |

This corrected live bundle matters because it is now manifest-faithful: `vlm_one_shot` actually executes the selected `fastvlm.cpu` stage under `vlm-one-shot-cpu-small`, rather than labeling the CPU manifest while reusing the old retained NPU probe path.

The grounded quality suite passed `9/9`:

- VLM caption mentions man
- VLM caption excludes dog
- VLM caption mentions suit
- VLM shirt color is blue
- voice transcript ends with `fella`
- voice transcript excludes `begin`
- multimodal caption mentions man
- multimodal caption excludes dog
- multimodal RAG hardware classification returns `npu`

### 7.2 Live Stage Probes

The live report also probes the retained stage lanes directly:

| Stage | Status | Latency ms |
| --- | --- | ---: |
| `whisper.cpu` | PASS | 610.0 |
| `whisper.npu` | PASS | 4711.0 |
| `fastvlm.npu` | PASS | 5667.911597993225 |
| `gemma270.cpu` | PASS | 726.3900649995776 |
| `gemma270.npu` | PASS | 53.16 |
| `embeddinggemma.cpu` | PASS | 639.417239 |
| `embeddinggemma.gpu` | PASS | 2403.483645 |

### 7.3 Live GQA Validation

There are three GQA-related layers in the live-device story.

1. Curated slice:
   - `5/5` pass
   - exact-output style checks on selected samples

2. Broader live-device study:
   - `20` cases
   - `12/20` correct
   - `0.60` accuracy
   - floor `0.55`
   - matcher: `lfm2vl_bench.eval_gqa.is_correct_gqa_answer`

3. Standalone broader benchmark:
   - `50` cases
   - `32/50` correct
   - `0.64` accuracy
   - floor `0.55`
   - mean latency `157.64184368 ms`
   - min latency `111.836771 ms`
   - max latency `246.444167 ms`

Table 8 compares the live GQA layers.

| Benchmark | Cases | Correct | Accuracy | Floor | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| Curated slice | 5 | 5 | 1.00 | exact pass set | semantically stable handpicked validation set |
| Live study | 20 | 12 | 0.60 | 0.55 | embedded in the live-device closure |
| Standalone benchmark | 50 | 32 | 0.64 | 0.55 | direct FastVLM NPU benchmark outside the full pipeline |

### 7.4 Repeated Holdout

The repeated holdout is the strongest repo-side stability artifact because it reruns the full selected workload set and stage-probe set twice with explicit cooldowns.

From [knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md](knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md):

- acceptance status: `pass`
- acceptance pass count: `31`
- acceptance fail count: `0`
- repeat count: `2`
- pass count: `2`
- fail count: `0`

Workload stability:

| Workload | Pass count | Stable output | Semantic pass | Mean latency ms | Min ms | Max ms |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| `multimodal_rag` | 2 / 2 | True | True | 6489.035938494477 | 6485.5342709961 | 6492.537605992853 |
| `vlm_one_shot` | 2 / 2 | True | True | 5786.120881494477 | 5785.288751992854 | 5786.9530109961 |
| `voice_assistant` | 2 / 2 | True | True | 441.24350000000004 | 431.492 | 450.995 |

Stage-probe stability:

| Stage | Pass count | Stable output | Mean latency ms |
| --- | ---: | --- | ---: |
| `embeddinggemma.cpu` | 2 / 2 | True | 639.122057 |
| `embeddinggemma.gpu` | 2 / 2 | True | 2402.625285 |
| `fastvlm.npu` | 2 / 2 | True | 5680.6378814944765 |
| `gemma270.cpu` | 2 / 2 | True | 762.40385100391 |
| `gemma270.npu` | 2 / 2 | True | 52.663 |
| `whisper.cpu` | 2 / 2 | True | 338.0 |
| `whisper.npu` | 2 / 2 | True | 332.0 |

Holdout quality stability:

- quality suite: `9` cases, `18/18` pass
- curated GQA slice: `5` cases, `10/10` pass
- broader GQA study:
  - `20` cases
  - `accuracy_mean = 0.6`
  - `accuracy_min = 0.6`
  - `accuracy_max = 0.6`

That means the current broader GQA study is not only above its floor but also stable across both repeated holdout runs.

## 8. Methods and Concepts

This section collects the core system concepts that recur across the repo.

### 8.1 Hybrid NPU

Hybrid NPU means the dominant model core runs on Qualcomm NPU/HTP, while unsupported helpers run on CPU. In this repo:

- `Gemma3-1B-IT` hybrid NPU means transformer on NPU, aux and embedder on CPU
- `gemma-3-270m-it` hybrid NPU means prefill/decode transformer on NPU, aux and embedder on CPU
- Whisper NPU means encoder and text decoder on QNN/HTP, helper subgraphs on CPU

### 8.2 TTFT, Prefill, Decode

- TTFT: time to first token
- Prefill: initial multimodal prompt processing before streaming decode
- Decode: iterative token generation after prefill

The FastVLM budget sweep showed that lowering visual token budgets helps TTFT by shrinking prefill work, not by accelerating decode.

### 8.3 Support-Aware Scheduling

KnobPilot does not pretend every stage/backend pairing is feasible. It schedules only over the verified stage registry and variant catalog, then scores candidates with the simulator. This matters because the repo has known broken lanes:

- FastVLM GPU decode
- Gemma GPU decode
- EmbeddingGemma NPU

### 8.4 Bounded Autoresearch

Autoresearch is not an unconstrained text loop. The checked-in controller:

- uses an explicit backend command
- guarantees at least `25` loops
- has a 10-minute interval mode
- switches to `measurement_required` if evidence becomes insufficient

In the measured bundle committed here, all `25` loops remain evidence-backed and no `measurement_required` transition occurred.

## 9. Negative Results, Failures, and Limits

The repository is strongest where it preserves failure honestly.

### 9.1 GPU Is Still the Main Backend Gap

No retained model is verified across `CPU + GPU + NPU`.

The GPU problem is not a single issue:

- `Gemma3-1B-IT` OpenCL decode logits are `NaN`
- `FastVLM-0.5B` GPU decode logits are `NaN`
- `Gemma3-1B-IT` WebGPU can drive device-wide memory pressure during graph initialization

### 9.2 Gemma1B CPU Is Benchmark-Valid But Not Semantically Clean

The repo keeps the CPU lane as `PASS with caveat` because benchmark execution works, yet exact-output semantics are inconsistent. That is a crucial distinction between “runnable” and “qualified.”

### 9.3 No Full Large-Scale Dataset Sweep

The repo explicitly does not claim:

- full dataset-scale end-to-end benchmarking
- a broad production-quality accuracy study
- full backend parity for all retained models

Instead, it claims:

- measured lane qualification
- live-device closure
- repeated holdout stability
- curated and broader GQA slices
- a standalone `50`-case live-device FastVLM benchmark

### 9.4 Overlap Remains a Design Problem

The CPU-decode / NPU-prefill overlap path is still blocked by the shared executor architecture and the missing explicit KV/state handoff contract. The repo documents this limitation directly and does not attribute unsupported concurrency wins to the scheduler.

## 10. Reproducibility and Verification Commands

The most important commands preserved by the repository are:

### Historical FastVLM budget sweep

```bash
env -u PYTHONHOME -u PYTHONPATH python3 scripts/fastvlm_cases_benchmark.py \
  --model artifacts/models/FastVLM-0.5B.qualcomm.sm8750.auxmaskrope_runtime.litertlm \
  --images IMAGES/person.jpeg IMAGES/download.jpeg IMAGES/images.jpeg \
  --budgets 96,128,160,192,224,256 \
  --warmup-runs 0 \
  --measured-runs 1 \
  --skip-build 1 \
  --max-num-tokens 384 \
  --answer-mode short \
  --output-dir artifacts/cases_benchmark/budget_sweep_20260308
```

### Historical FastVLM GQA exact-answer evaluation

```bash
python3 scripts/run_fastvlm_litert_gqa_eval.py ...
```

The exact parameterization is documented in [2026-03-09-fastvlm-gqa-short-answer-results.md](2026-03-09-fastvlm-gqa-short-answer-results.md).

### Measured KnobPilot bundle

```bash
python3 scripts/build_knobpilot_measured_bundle.py \
  --output-dir docs/reports/knobpilot_measured_bundle_20260316
```

### Live-device KnobPilot closure

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir docs/reports/knobpilot_end_to_end_live_20260316 \
  --run-live-device
```

### Repeated live-device holdout

```bash
python3 scripts/run_knobpilot_end_to_end.py \
  --output-dir docs/reports/knobpilot_end_to_end_live_holdout_20260316 \
  --run-live-device-holdout \
  --live-repeat-count 2 \
  --live-cooldown-seconds 5
```

### Standalone 50-case FastVLM benchmark

```bash
python3 scripts/run_live_device_fastvlm_gqa_study.py \
  --output-dir docs/reports/fastvlm_live_device_gqa_benchmark_20260316 \
  --sample-n 50 \
  --minimum-accuracy 0.55
```

### Whisper STT verification

```bash
./gradlew :app:testDebugUnitTest \
  --tests com.qidk.fastvlm.core.speech.WhisperKitTranscriptAccumulatorTest \
  --tests com.qidk.fastvlm.core.speech.WhisperKitSttProfileTest

./gradlew :app:connectedDebugAndroidTest \
  -Pandroid.testInstrumentationRunnerArguments.class=com.qidk.fastvlm.speech.WhisperKitSttInstrumentedTest
```

## 11. Artifact Index

The following files are the main evidence surfaces for this paper:

- [2026-03-08-cases-fastvlm-progress.md](2026-03-08-cases-fastvlm-progress.md)
- [2026-03-08-fastvlm-budget-sweep.md](2026-03-08-fastvlm-budget-sweep.md)
- [2026-03-08-fastvlm-intelligent-pruning.md](2026-03-08-fastvlm-intelligent-pruning.md)
- [2026-03-08-fastvlm-overlap-blocker.md](2026-03-08-fastvlm-overlap-blocker.md)
- [2026-03-09-fastvlm-gqa-short-answer-results.md](2026-03-09-fastvlm-gqa-short-answer-results.md)
- [verified_backend_matrix_20260315.md](verified_backend_matrix_20260315.md)
- [litert_matrix_20260315_status_workspace.md](litert_matrix_20260315_status_workspace.md)
- [stt_matrix_20260315_workspace.md](stt_matrix_20260315_workspace.md)
- [knobpilot_measured_bundle_20260316/report.md](knobpilot_measured_bundle_20260316/report.md)
- [knobpilot_measured_bundle_20260316/acceptance_report.md](knobpilot_measured_bundle_20260316/acceptance_report.md)
- [knobpilot_measured_bundle_20260316/simulator_verification.json](knobpilot_measured_bundle_20260316/simulator_verification.json)
- [knobpilot_measured_bundle_20260316/workload_comparisons.json](knobpilot_measured_bundle_20260316/workload_comparisons.json)
- [knobpilot_end_to_end_live_20260316/live_device/report.md](knobpilot_end_to_end_live_20260316/live_device/report.md)
- [knobpilot_end_to_end_live_20260316/status.md](knobpilot_end_to_end_live_20260316/status.md)
- [knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md](knobpilot_end_to_end_live_holdout_20260316/live_device_holdout/holdout_report.md)
- [knobpilot_end_to_end_live_holdout_20260316/status.md](knobpilot_end_to_end_live_holdout_20260316/status.md)
- [fastvlm_live_device_gqa_benchmark_20260316/report.md](fastvlm_live_device_gqa_benchmark_20260316/report.md)
- [gemma270_npu_htp_full_sweep_20260316/report.md](gemma270_npu_htp_full_sweep_20260316/report.md)
- [knobpilot_hardware_profile_sweep_measured_htp_20260316/report.md](knobpilot_hardware_profile_sweep_measured_htp_20260316/report.md)
- [gemma270_npu_vtcm_sweep_20260316/report.md](gemma270_npu_vtcm_sweep_20260316/report.md)
- [gemma270_npu_htp_vtcm_combo_sweep_20260316/report.md](gemma270_npu_htp_vtcm_combo_sweep_20260316/report.md)
- [knobpilot_hardware_profile_sweep_measured_vtcm_20260316/report.md](knobpilot_hardware_profile_sweep_measured_vtcm_20260316/report.md)
- [knobpilot_foundation_status_20260316.md](knobpilot_foundation_status_20260316.md)

## 12. Addendum: Measured Qualcomm HTP and VTCM Sweeps

After the original paper draft, the repository added a measured Qualcomm HTP full sweep on the retained `gemma270.npu` hybrid LiteRT-LM lane, then a measured VTCM sweep on the same lane, and then propagated those measurements into new streaming hardware-profile sweeps.

### 12.1 Gemma270 NPU HTP mode surface

The measured artifact is [gemma270_npu_htp_full_sweep_20260316/report.md](gemma270_npu_htp_full_sweep_20260316/report.md). It evaluates all `10` public Qualcomm HTP performance modes on the connected `SM8750` device using the already-qualified `gemma270.npu` hybrid path and the exact-output prompt `Reply exactly with OK.`.

Measured ranking:

| Mode | Latency ms | Relative to burst |
| --- | ---: | ---: |
| `burst` | `52.74` | `1.000x` |
| `high_performance` | `63.07` | `0.836x` |
| `sustained_high_performance` | `64.50` | `0.818x` |
| `balanced` | `88.12` | `0.598x` |
| `low_balanced` | `93.05` | `0.567x` |
| `high_power_saver` | `116.80` | `0.452x` |
| `power_saver` | `123.03` | `0.429x` |
| `low_power_saver` | `177.04` | `0.298x` |
| `extreme_power_saver` | `261.37` | `0.202x` |
| `default` | `316.53` | `0.167x` |

All `10` modes stayed semantically valid on the retained exact-output check. The strongest system takeaway is that the local LiteRT-LM default behavior for this path should not be treated as equivalent to Qualcomm `default`: measured `burst` is about `6.00x` faster than measured `default` on this device/model lane.

### 12.2 Streaming measured-HTP hardware profile sweep

The follow-on artifact is [knobpilot_hardware_profile_sweep_measured_htp_20260316/report.md](knobpilot_hardware_profile_sweep_measured_htp_20260316/report.md). During the first attempt to regenerate the expanded hardware-profile surface with measured HTP data, the original implementation expanded the full `base_rows × profiles` surface into memory and the Python process reached unsafe host memory usage. The repository now fixes that by using a streaming CSV writer plus incremental summary aggregation.

The measured-HTP hardware profile sweep now:

- evaluates `1,344,672` rows safely on the host
- keeps the full `surface.csv`
- avoids materializing the expanded surface in RAM
- composes measured CPU-thread profiles and measured NPU HTP profiles in one run

In the current measured-HTP sweep, the best-profile winners do not change relative to the earlier doc-modeled sweep:

- `vlm_one_shot`: still prefers `doc_modeled_cache_hot`
- `voice_assistant`: still prefers `doc_modeled_cache_hot`
- `multimodal_rag`: still prefers `doc_modeled_cache_hot`

That negative result is still useful. It means the measured Gemma270 HTP gains are real and substantial on the isolated small-SLM NPU lane, but those gains do not automatically become the dominant best-profile choice for the retained mixed workload surface under the current simulator composition.

### 12.3 Gemma270 NPU VTCM size surface

The measured artifact is [gemma270_npu_vtcm_sweep_20260316/report.md](gemma270_npu_vtcm_sweep_20260316/report.md). It evaluates the public VTCM-size surface `0,2,4,8 MB` on the same connected `SM8750` device using the already-qualified `gemma270.npu` hybrid path and the exact-output prompt `Reply exactly with OK.`.

Measured ranking:

| VTCM size | Latency ms | Relative to 0 MB |
| --- | ---: | ---: |
| `8 MB` | `49.656` | `1.094x` |
| `2 MB` | `50.230` | `1.081x` |
| `4 MB` | `51.908` | `1.046x` |
| `0 MB` | `54.309` | `1.000x` |

All `4` settings stayed semantically valid on the retained exact-output check. The key systems takeaway is that the LiteRT/QNN default `0 MB` setting, which means “use the maximum available VTCM,” is not the fastest observed choice on this lane; the explicit `8 MB` setting is measurably better on this device/model combination.

### 12.4 Streaming measured-VTCM hardware profile sweep

The follow-on artifact is [knobpilot_hardware_profile_sweep_measured_vtcm_20260316/report.md](knobpilot_hardware_profile_sweep_measured_vtcm_20260316/report.md). This run extends the streaming measured-HTP surface with measured NPU VTCM profiles derived from the new Gemma270 VTCM sweep.

The measured-VTCM hardware profile sweep:

- evaluates `768,384` rows safely on the host
- keeps the full `surface.csv`
- avoids materializing the expanded surface in RAM
- composes measured CPU-thread, measured NPU HTP, and measured NPU VTCM profiles in one run

In the current measured-VTCM sweep, the best-profile winners are:

- `vlm_one_shot`: `doc_modeled_cache_hot`
- `voice_assistant`: `doc_modeled_cache_hot`
- `multimodal_rag`: `doc_modeled_cache_hot`

After the corrected FastVLM cold-start calibration, measured Gemma270 VTCM remains a real single-stage NPU lever, but it does not change the nominal mixed-workload winner set in the checked-in scheduler surface.

### 12.5 Bounded HTP+VTCM interaction sweep

The measured artifact is [gemma270_npu_htp_vtcm_combo_sweep_20260316/report.md](gemma270_npu_htp_vtcm_combo_sweep_20260316/report.md). It evaluates a bounded `5 × 4 = 20` cross-product over:

- HTP modes: `default`, `sustained_high_performance`, `burst`, `high_performance`, `balanced`
- VTCM sizes: `0`, `2`, `4`, `8 MB`

All `20` combinations stayed semantically valid on the retained exact-output check. The fastest measured combination is:

- `burst + 0 MB`: `49.459 ms`

Relative to the explicit baseline `default + 0 MB` at `311.682 ms`, that is a measured `6.302x` speedup. The important negative result is that the individually best HTP and VTCM settings do not stack into a new winner on this lane:

- `burst + 0 MB`: `49.459 ms`
- `burst + 8 MB`: `49.850 ms`

The gap is small, but it is real in the current measured artifact. This means the right interpretation of the earlier single-knob sweeps is not “always combine the local winners,” but “measure the interaction surface explicitly.”

### 12.6 Gemma270 NPU HVX thread surface

The measured artifact is [gemma270_npu_hvx_sweep_20260316/report.md](gemma270_npu_hvx_sweep_20260316/report.md). It evaluates the bounded HVX-thread surface `0,1,2,4` on the same connected `SM8750` device using the already-qualified `gemma270.npu` hybrid path and the exact-output prompt `Reply exactly with OK.`.

Measured ranking:

| num_hvx_threads | Latency ms | Relative to 0 |
| --- | ---: | ---: |
| `2` | `51.324` | `1.0013x` |
| `0` | `51.390` | `1.0000x` |
| `4` | `53.508` | `0.9604x` |
| `1` | `54.066` | `0.9505x` |

All `4` settings stayed semantically valid on the retained exact-output check. The systems takeaway is mostly negative: HVX-thread tuning is effectively flat on the retained single-model Gemma270 NPU lane. The best measured point, `2`, improves over the `0` baseline by only `0.13%`, which is too small to justify scheduler preference or additional runtime complexity in the current repo.

### 12.7 Gemma270 NPU graph-priority surface

The measured artifact is [gemma270_npu_graph_priority_sweep_20260316/report.md](gemma270_npu_graph_priority_sweep_20260316/report.md). It evaluates the public graph-priority surface `default,low,normal,normal_high,high` on the same connected `SM8750` device using the already-qualified `gemma270.npu` hybrid path and the exact-output prompt `Reply exactly with OK.`.

Measured ranking:

| Graph priority | Latency ms | Relative to default |
| --- | ---: | ---: |
| `default` | `49.498` | `1.000x` |
| `normal_high` | `52.329` | `0.946x` |
| `low` | `52.399` | `0.945x` |
| `high` | `53.108` | `0.932x` |
| `normal` | `55.205` | `0.897x` |

All `5` priorities stayed semantically valid on the retained exact-output check. On this isolated single-model lane, `default` is best and every non-default priority is slower. That aligns with the repo/docs interpretation that graph priority is mainly a multi-graph contention knob, not a single-model latency knob.

### 12.8 Streaming measured-HVX hardware profile sweep

The follow-on artifact is [knobpilot_hardware_profile_sweep_measured_hvx_20260316/report.md](knobpilot_hardware_profile_sweep_measured_hvx_20260316/report.md). This run extends the streaming measured-VTCM surface with measured NPU HVX profiles derived from the new Gemma270 HVX sweep.

The measured-HVX hardware profile sweep:

- evaluates `768,384` rows safely on the host
- keeps the full `surface.csv`
- avoids materializing the expanded surface in RAM
- composes measured CPU-thread, measured NPU HTP, measured NPU VTCM, and measured NPU HVX profiles in one run

In the current measured-HVX sweep, the best-profile winners do not change relative to the measured-VTCM surface:

- `vlm_one_shot`: still `doc_modeled_cache_hot`
- `voice_assistant`: still `doc_modeled_cache_hot`
- `multimodal_rag`: still `doc_modeled_cache_hot`

That is another useful negative result. It means the measured HVX surface is too flat to influence the current mixed workload composition, and the hardware-profile scheduler should continue to rank VTCM and CPU-thread evidence above HVX on the present artifact base.

### 12.9 CPU and hybrid-NPU cache-state surfaces

The repository now also includes explicit cache-state measurements for the retained Gemma270 CPU and hybrid-NPU lanes, plus a follow-on streaming hardware-profile sweep that incorporates those measured cache surfaces.

The CPU artifact is [gemma270_cpu_cache_sweep_20260316/report.md](gemma270_cpu_cache_sweep_20260316/report.md). It evaluates `nocache`, `cold_cache`, and `warm_cache` on the already-qualified `gemma270.cpu` LiteRT-LM lane and fails fast unless the cold run emits XNNPACK cache-build markers and the warm run emits XNNPACK cache-load markers.

Measured CPU results:

| Cache state | Latency ms | Relative to nocache |
| --- | ---: | ---: |
| `nocache` | `1546.9585` | `1.000x` |
| `cold_cache` | `1028.8265` | `1.504x` |
| `warm_cache` | `749.7235` | `2.063x` |

This is a strong startup-latency result. It shows that XNNPACK weight-cache reuse is a first-order lever on the retained short-prompt Gemma270 CPU lane.

The hybrid-NPU artifact is [gemma270_npu_cache_sweep_20260316/report.md](gemma270_npu_cache_sweep_20260316/report.md). This sweep matters less for raw latency and more for proving the cache plumbing is correct. The main Gemma270 transformer is still a precompiled Qualcomm NPU bundle, so the only place a weight-cache optimization can help is the CPU helper subgraphs used in the accepted hybrid NPU path.

Measured hybrid-NPU results:

| Cache state | Latency ms | Relative to nocache |
| --- | ---: | ---: |
| `nocache` | `51.589` | `1.000x` |
| `cold_cache` | `54.065` | `0.954x` |
| `warm_cache` | `52.191` | `0.988x` |

The structural result is the key one here. The cold run now builds:

- `gemma3-270m-it-q8.qualcomm.sm8750.litertlm.tf_lite_aux.xnnpack_cache`
- `gemma3-270m-it-q8.qualcomm.sm8750.litertlm.tf_lite_embedder.xnnpack_cache`

and the warm run loads both helper caches successfully. The measured warm-versus-cold gain is only `1.036x`, which is exactly what the architecture suggests: the main transformer remains on precompiled Qualcomm NPU, so only the CPU helper subgraphs benefit.

The follow-on streaming artifact is [knobpilot_hardware_profile_sweep_measured_cache_20260316/report.md](knobpilot_hardware_profile_sweep_measured_cache_20260316/report.md). This run extends the earlier measured-HVX surface with both measured CPU and measured NPU cache-state profiles.

The measured-cache hardware profile sweep:

- evaluates `864,432` rows across the same `4` runtime states
- remains memory-safe by streaming the full surface directly to `surface.csv`
- composes measured CPU-thread, measured CPU-cache, measured NPU HTP, measured NPU VTCM, measured NPU helper-cache, and measured NPU HVX profiles in one run

In the current measured-cache sweep, the best-profile winners are:

- `vlm_one_shot`: `measured_cpu_cache_warm`
- `voice_assistant`: `measured_cpu_cache_warm`
- `multimodal_rag`: `measured_cpu_cache_warm`

This is the important scheduler-level result from the cache work. Once measured cache-state evidence is added and the FastVLM cold-start path is calibrated correctly, CPU warm-cache becomes the dominant nominal hardware-level lever in the checked-in mixed-workload surface.

## Conclusion

From `2026-03-08` through `2026-03-16`, this repository evolved from a FastVLM runtime experiment branch into a broader edge-AI lab for `SM8750` that now contains:

- verified LiteRT CPU/NPU bring-up for VLM and SLM lanes
- verified Whisper STT CPU/NPU bring-up
- truthful GPU failure analysis
- measured FastVLM token-budget and GQA studies
- a support-aware KnobPilot control plane with calibrated stage evidence
- bounded `25`-loop autoresearch
- live-device closure
- repeated holdout stability
- a standalone `50`-case live-device FastVLM benchmark
- a measured `10`-mode Qualcomm HTP sweep on the retained `gemma270.npu` lane
- a streaming measured-HTP hardware profile sweep that scales to `1,344,672` rows without unsafe host memory use
- a measured `4`-setting Qualcomm VTCM sweep on the retained `gemma270.npu` lane
- a streaming measured-VTCM hardware profile sweep that scales to `768,384` rows and preserves the negative result that measured Gemma270 VTCM does not change the nominal mixed-workload winner set after corrected cold-start calibration
- a bounded measured `HTP × VTCM` interaction sweep showing that the single-knob winners do not stack into a faster combined Gemma270 NPU setting
- a measured `4`-setting Qualcomm HVX sweep showing that HVX-thread tuning is effectively flat on the retained single-model Gemma270 NPU lane
- a measured `5`-setting Qualcomm graph-priority sweep showing that `default` remains best on the retained single-model Gemma270 NPU lane
- a measured Gemma270 CPU cache sweep showing a real `2.063x` warm-cache speedup over explicit `nocache`
- a measured Gemma270 hybrid-NPU helper-cache sweep proving end-to-end helper cache build/load correctness, with a small measured `1.036x` warm-versus-cold effect because only CPU helper subgraphs benefit
- a streaming measured-cache hardware profile sweep that scales to `864,432` rows and promotes `measured_cpu_cache_warm` to the best checked-in nominal hardware profile for all three retained workloads
- a streaming measured-HVX hardware profile sweep that scales to `768,384` rows and confirms that measured HVX profiles do not change any mixed-workload winner in the current evidence set

The strongest final claim the current repo can make is not universal backend parity. It is that the repository now provides an honest, measured, and reproducible edge-AI systems record for `SM8750`, with explicit success criteria, explicit failure surfaces, and enough checked-in evidence to reproduce the key runtime, scheduling, and live-device findings without hiding the hard parts.
