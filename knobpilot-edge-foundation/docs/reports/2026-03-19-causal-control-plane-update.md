# Causal Control Plane Update

Date: `2026-03-19`

## What changed

The paper was rewritten to make the main contribution a causal resident-window execution-envelope control plane rather than a generic cache-aware scheduler.

The updated narrative now centers on four explicit control decisions:
- admissible execution-envelope filtering
- resident-window lifetime
- phase ownership
- transfer / handoff cost

## New causal evidence framing

The main paper now includes an explicit causal ablation matrix backed by the existing artifact set:
- resident-window lifetime: lazy warm-open vs serialized preload
- cache residency: Gemma1B CPU warm-cache and live resident-window service
- phase ownership: voice and RAG heterogeneous winners
- transfer / handoff cost: stage-composition differences at the same transfer estimate
- VTCM refinement: bounded NPU-local scratch gains inside already-good NPU envelopes
- state tracking: warm, cold, reset, and repeated-window behavior

## Scope kept out of the main claim

The separate split-path LiteRT / prefill-decode handoff idea remains future-work context only. It is not promoted as a headline result because it is not directly measured in the current artifact.

## Verification

Executed:

```bash
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Result:
- paper rebuilt successfully
- final PDF generated at `docs/papers/sm8750_cases_20260316/main.pdf`
- final page count: `10`

## Notes

The new causal matrix is intentionally bounded:
- rows with clean direct pairwise contrasts are reported as such
- rows supported by axis-level evidence are labeled accordingly
- no unsupported `no-transfer` or `no-state` latency numbers were fabricated
