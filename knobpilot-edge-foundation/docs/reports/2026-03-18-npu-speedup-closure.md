# 2026-03-18 NPU Speedup Closure

## Scope

This note closes the March 18 NPU branch:

1. deeper `gemma1b.npu` HTP/profile tuning
2. retained NPU-first `voice_assistant` variants
3. retained NPU-first `multimodal_rag` variants

The goal was to keep only passing live results that materially improve the retained CPU/NPU story and reject flat or unstable branches.

## Verified starting point

- `gemma1b.npu` VTCM sweep best:
  - `8 MB`
  - `72.496 ms`
  - `1.285257x` vs `0 MB`
- `gemma1b.npu` cache sweep best:
  - `warm_cache`
  - `1.043866x` vs `nocache`
- `gemma1b.npu` HVX sweep best:
  - `4 threads`
  - `1.021089x` vs `0 threads`
- retained heterogeneous workload winners before March 18 NPU closure:
  - `voice_assistant`: `voice-assistant-hybrid-small`, `2.286133x` vs static CPU
  - `multimodal_rag`: `multimodal-rag-mixed-cpu`, `1.267771x` vs best non-selected live candidate

## New live results

### Gemma1B NPU HTP sweep

Artifact:
- [gemma1b_npu_htp_sweep_20260318/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_htp_sweep_20260318/report.json)

Summary:
- baseline mode: `burst`
- best mode: `burst`
- best speedup vs baseline: `1.0x`
- status: `pass`

Decision:
- `REJECT` as a positive paper result
- reason: HTP is flat on `gemma1b.npu` under the retained direct-live lane

### Gemma1B NPU HTP + VTCM combo sweep

Artifact:
- [gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_htp_vtcm_combo_sweep_20260318/report.json)

Summary:
- baseline: `burst, 0 MB`
- best combination: `burst, 0 MB`
- best speedup vs baseline: `1.0x`
- status: `pass`

Decision:
- `REJECT` as a positive paper result
- reason: the retained combo search does not improve on the already-retained `gemma1b.npu` VTCM-only winner

### Retained voice NPU-first variants

Artifact:
- [voice_npu_first_variants_20260318/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_npu_first_variants_20260318/report.json)

Rows:
- `voice-default`: `664.362 ms`
- `voice-vtcm-8mb`: `662.206 ms`
- `voice-htp-burst`: `661.343 ms`
- `voice-htp-burst-vtcm-8mb`: `640.953 ms`

Summary:
- best variant: `voice-htp-burst-vtcm-8mb`
- speedup vs retained baseline: `1.036522x`
- pass rows: `4/4`

Decision:
- `ACCEPT`
- reason: all variants passed and the combined `HTP=burst + VTCM=8MB` setting gives a stable end-to-end gain on the retained hybrid voice winner

### Retained RAG NPU-first variants

Artifact:
- [rag_npu_first_variants_20260318/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/rag_npu_first_variants_20260318/report.json)

Rows:
- `rag-default`: `6787.207 ms`
- `rag-vtcm-8mb`: `6527.816 ms`
- `rag-htp-burst`: `6389.489 ms`
- `rag-htp-burst-vtcm-8mb`: `6430.971 ms`

Summary:
- best variant: `rag-htp-burst`
- speedup vs retained baseline: `1.062246x`
- pass rows: `4/4`

Decision:
- `ACCEPT`
- reason: all variants passed and the retained RAG winner benefits from explicit HTP tuning on `gemma270.npu`

## Updated keep/reject summary

Keep:
- `gemma1b.cpu` resident-window scheduler
  - `req16,t8`: `9.611909x` vs `nocache`
  - `req32,t8`: `9.903430x` vs `nocache`
- `gemma1b.npu` VTCM tuning
  - `1.285257x` vs `0 MB`
- `voice_assistant` retained hybrid NPU tuning
  - `1.036522x` over the retained voice baseline
- `multimodal_rag` retained mixed NPU tuning
  - `1.062246x` over the retained RAG baseline
- `gemma270.cpu` repeated service window
  - secondary repeated-cache win
- `fastvlm.cpu` repeated service window
  - small repeated-cache win

Reject:
- `gemma1b.npu` HTP-only
  - flat at `1.0x`
- `gemma1b.npu` HTP+VTCM combo
  - flat at `1.0x` relative to `burst,0MB`
- generic mixed online scheduler as the main speedup story
  - still too small or unstable

## Bounded conclusion

The heavy speedup story remains CPU-resident service windows around `gemma1b.cpu`. The NPU story is real but narrower: `gemma1b.npu` benefits materially from VTCM, while the retained heterogeneous pipelines gain an additional bounded refinement from explicit NPU tuning on the `gemma270.npu` stage. HTP is not a first-order knob for direct `gemma1b.npu` execution, but it is useful as an end-to-end refinement inside the retained voice and RAG winners.
