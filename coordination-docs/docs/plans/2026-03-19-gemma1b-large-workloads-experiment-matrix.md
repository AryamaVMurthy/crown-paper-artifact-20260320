# Gemma1B Large Workloads Experiment Matrix

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Define the exact workload, baseline, ablation, and success matrix for live `Gemma1B`-centered large-workload experiments before any paper replacement.

**Architecture:** The next-stage experiments stay in the same paper direction: resident-window execution-envelope control with lease-gated state, explicit phase ownership, sparse-horizon family pruning, and bounded `HTP` / `VTCM` refinement. The only new workloads are existing large `Gemma1B` response-stage lanes already present in code or measured artifacts.

**Tech Stack:** Python scheduler/runtime, LiteRT/LiteRT-LM, existing device runner scripts, report builders, live QIDK SM8750 device execution.

---

## Workloads

### Workload A: `large_multimodal_rag_gemma1b`

**Primary manifest**
- `multimodal-rag-large`

**Representative measured manifest**
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out128`

**Stage structure**
- image understanding: `fastvlm`
- retrieval / rerank: `embeddinggemma`
- response generation: `gemma1b`

**Phase-ownership pattern to evaluate**
- `cpu -> cpu -> npu` first
- only introduce other ownership patterns if they are already support-safe in code

**State regimes**
- cold cache
- warm cache
- resident-window repeated stream
- reset-heavy holdout only if the quality gates survive it

**Bounded-quality checks**
- retained negative-control and exact-output checks used by the live RAG path
- fail fast if the large `Gemma1B` response stage still violates the bounded-quality gate

### Workload B: `large_voice_assistant_gemma1b`

**Primary manifests**
- `voice-assistant-cpu-large`
- `voice-assistant-npu-large`

**Representative measured manifest**
- `voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam2.ctx1024.out128`

**Stage structure**
- speech transcription: `whisper`
- response generation: `gemma1b`

**Phase-ownership pattern to evaluate**
- `cpu -> npu` first
- keep `cpu -> cpu` as the large-model static control

**State regimes**
- cold cache
- warm cache
- resident-window repeated stream

**Bounded-quality checks**
- retained exact-output yes/no control prompt
- fail fast if the large `Gemma1B` lane still violates it

## Baselines

Each large workload must be compared against the following, where support-safe:

1. static CPU-heavy
2. static hybrid / NPU-heavy
3. placement-only
4. cache-oblivious
5. transfer-oblivious
6. current retained paper winner for the same workload family

## Mandatory Ablations

For each large workload, run:

1. no lease gate
2. no resident-window control
3. no phase-ownership gate
4. no `HTP` / `VTCM` combo refinement
5. no sparse-horizon family gate

## Metrics

Always report:

- mean latency
- p50 latency
- p95 latency
- end-to-end speedup versus the strongest static baseline
- selected-manifest or selected-envelope identity
- bounded-quality result
- explicit gate decisions:
  - lease action
  - resident-window action
  - selected backend family
  - selected `HTP`
  - selected `VTCM`

## Promotion Rules

`Gemma1B` large workloads may replace current paper cases only if they satisfy all of the following:

1. live bounded-quality checks pass
2. the workload is support-safe without hidden fallback
3. the end-to-end speedup is stronger than the current retained family result, or
4. the workload materially strengthens the paper’s core control-plane story while remaining numerically competitive

If these conditions are not met, keep the current paper cases and treat the large `Gemma1B` workloads as next-stage investigation only.

## Immediate Execution Order

1. make the large `Gemma1B` lanes live-scheduler-visible again behind explicit quality gates
2. add `gemma1b.npu` combo-bank selection as a first-class control path
3. run large voice closure first
4. run large multimodal RAG closure second
5. only then decide whether any paper case should be replaced
