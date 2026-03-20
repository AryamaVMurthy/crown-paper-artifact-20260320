# 2026-03-18 Paper Closure Summary

## Scope closed

This slice closes the March 18 paper-strengthening loop for:

1. repeated-window cache scheduling results
2. deeper retained NPU tuning
3. manuscript update and rebuild

## Final kept results

### Main cache-aware result

- `gemma1b.cpu` resident-window scheduling remains the dominant systems win.
- Verified live points:
  - `req16,t8`: `9.611909x` vs `nocache`
  - `req32,t8`: `9.903430x` vs `nocache`
- Measured surface still provides the larger bounded upper window:
  - preload-inclusive best at `req64,t8`: `16.050009x`

### Secondary repeated-window results

- `gemma270.cpu`
  - up to `1.916265x`
- `fastvlm.cpu`
  - up to `1.437808x`

### Retained NPU results

- `gemma1b.npu` direct knob result:
  - VTCM `8 MB`: `1.285257x`
- retained pipeline refinements:
  - `voice_assistant`: `1.036522x` with `gemma270.npu` `HTP=burst + VTCM=8MB`
  - `multimodal_rag`: `1.062246x` with `gemma270.npu` `HTP=burst`

## Kept bounded negatives

- `gemma1b.npu` HTP sweep is flat: `1.0x`
- `gemma1b.npu` HTP+VTCM combo sweep is flat: `1.0x`
- generic mixed-stream online scheduling is still not a strong headline win

## Paper state

Updated manuscript:
- [main.tex](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex)
- [main.pdf](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.pdf)

The paper now reflects:
- main heavy win: repeated `gemma1b.cpu` resident-window scheduling
- secondary but real NPU story: bounded stage tuning for retained heterogeneous voice and RAG winners
- explicit negative evidence that direct `gemma1b.npu` HTP tuning is flat

## Verification state

Completed:
- targeted unit tests for the new NPU runners
- Python compile checks for all touched scripts
- full `pdflatex -> bibtex -> pdflatex -> pdflatex` rebuild

PDF status:
- rebuilt on `2026-03-18`
- page count: `12`

## Next scope if reopened

This slice is complete. If work continues, the next justified branches are:

1. mixed-stream scheduler recovery after voice-path instability is isolated
2. paper polishing and compression
3. repo cleanup and PR/commit preparation
