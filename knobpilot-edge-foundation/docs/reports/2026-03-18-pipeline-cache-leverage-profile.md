# 2026-03-18 Pipeline Cache-Leverage Profile

This pass combines:
- heterogeneous retained pipeline decomposition
- stage-level cache / thread / VTCM sweeps
- repeated service-window live reruns

The goal is to answer a scheduler question directly:

> where does cache-aware control change end-to-end outcome enough to deserve a first-class scheduling path?

## Canonical pipeline decomposition

Source:
- [heterogeneous_stage_decomposition_20260318/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/heterogeneous_stage_decomposition_20260318/report.json)
- [backend_win_region_20260318/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/backend_win_region_20260318/report.json)

Retained winners:

| workload | best manifest | backend pattern | headline speedup | interpretation |
| --- | --- | --- | --- | --- |
| `vlm_one_shot` | `vlm-one-shot-cpu-small` | `cpu` | `1.0x` retained cold-cache winner | whole-workload warm-state is weak; cache is not the main selector here |
| `voice_assistant` | `voice-assistant-hybrid-small` | `cpu->npu` | `2.286133x` | backend ownership is the dominant lever, not warm cache |
| `multimodal_rag` | `multimodal-rag-mixed-cpu` | `npu->cpu->npu` | `1.267771x` | retrieval ownership matters more than generic warm-state logic |

Implication:
- canonical retained pipelines are dominated first by backend ownership
- generic cache-aware manifest switching is not producing heavy incremental wins on top of that

## Stage-level first-order levers

Source:
- [gemma1b_cpu_cache_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_sweep_20260317/report.json)
- [gemma1b_cpu_thread_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_thread_sweep_20260317/report.json)
- [gemma1b_npu_vtcm_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_npu_vtcm_sweep_20260317/report.json)
- [gemma270_cpu_cache_sweep_20260316/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma270_cpu_cache_sweep_20260316/report.json)
- [fastvlm_cpu_cache_sweep_20260317/report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/fastvlm_cpu_cache_sweep_20260317/report.json)

Measured leverage ranking:

| stage | best measured lever | best speedup |
| --- | --- | --- |
| `gemma1b.cpu` | warm CPU cache | `8.389624x` |
| `gemma1b.cpu` | CPU threads | `3.746212x` |
| `gemma270.cpu` | warm CPU cache | `2.063372x` |
| `fastvlm.cpu` | warm CPU cache | `1.332956x` |
| `gemma1b.npu` | VTCM | `1.285257x` |

Implication:
- only the Gemma CPU stages have large enough cache leverage to justify a specialized repeated-window scheduler
- FastVLM cache reuse is real, but second-tier
- VTCM is useful, but it is not a heavy stream-level lever on its own

## Repeated service-window reruns

Source:
- [2026-03-18-repeated-service-window-ranking.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/2026-03-18-repeated-service-window-ranking.md)

Fresh live repeated-window ranking:

| stage | best fresh live speedup vs nocache | best fresh live setting |
| --- | --- | --- |
| `gemma1b.cpu` | `9.611909x` | `request_count=16`, `threads=8`, `cold_then_warm` |
| `gemma270.cpu` | `1.916265x` | `request_count=16`, `threads=8`, `cold_then_warm` |
| `fastvlm.cpu` | `1.437808x` | `request_count=8`, `cold_then_warm` |

Implication:
- the only heavy cache-aware end-to-end speedup is still `gemma1b.cpu`
- `gemma270.cpu` and `fastvlm.cpu` are real repeated-window wins, but secondary
- preload remains worse than `cold_then_warm` once preload cost is counted

## Scheduler conclusion

The measured scheduler hierarchy should be:

1. Canonical mixed VLM / voice / RAG requests:
   - choose bounded manifest by backend ownership and first-order knobs
   - do not expect heavy extra cache wins

2. Repeated same-model service / agent communication windows:
   - route to resident-window control when the repeated stage has a measured service-window gain above threshold
   - current strong path: `gemma1b.cpu`
   - current secondary paths: `gemma270.cpu`, `fastvlm.cpu`

This is the cleanest end-to-end interpretation of all retained live evidence:
- pipeline-level heterogeneity determines the canonical winners
- cache-aware resident windows determine the heavy same-model service wins
