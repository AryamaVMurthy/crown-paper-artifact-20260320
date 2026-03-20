# March 18, 2026 Mixed-Stream Pressure Stability

## What changed

I promoted the retained 3-run default mixed-stream holdout into a clean paper-facing pressure-stability report:

- [mixed_stream_pressure_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/mixed_stream_pressure_20260318/report.md)

## Retained findings

Under repeated mixed execution, the support-aware cache-aware reference policy keeps all four step manifests stable:

- `multimodal_rag` -> `multimodal-rag-mixed-cpu`
- `vlm_one_shot` after RAG -> `vlm-one-shot-cpu-small`
- `voice_assistant` after VLM -> `voice-assistant-hybrid-small`
- repeated `vlm_one_shot` -> `vlm-one-shot-cpu-small`

Bounded stability metrics:

- total mean latency: `28521.1026 ms`
- total latency spread across 3 runs: `24.9229 ms`
- per-step spread stays bounded:
  - RAG cold step: `25.62 ms`
  - voice-after-VLM step: `27.78 ms`
  - repeated VLM step: `63.46 ms`

The budgeted warmset policy keeps the same stable manifest choices but does not beat the retained cache-aware reference (`28555.1895 ms` vs `28521.1026 ms`). The serialized preload policy also keeps the same choices and is substantially slower (`37729.6275 ms`).

## Why it matters for the paper

This closes an explanatory gap in the mixed-stream section:

- the heterogeneous winners are not just isolated baseline winners
- they remain stable under repeated mixed-stream interference
- serialized preload does not improve manifest choice in this family; it only adds cost

## Verification

- `python3 -m unittest scripts.tests.test_build_mixed_stream_pressure_report scripts.tests.test_generate_sm8750_cases_latex_assets -v`
- `python3 -m py_compile scripts/build_mixed_stream_pressure_report.py scripts/tests/test_build_mixed_stream_pressure_report.py`
- `python3 scripts/build_mixed_stream_pressure_report.py --output-dir docs/reports/mixed_stream_pressure_20260318`
- `python3 scripts/generate_sm8750_cases_latex_assets.py --output-dir docs/papers/sm8750_cases_20260316/figures`
