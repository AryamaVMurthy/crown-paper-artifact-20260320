# March 18, 2026 Stream Drift Stability

## What changed

I promoted retained mixed-stream base, refresh, and holdout artifacts into a stream-level drift report:

- [stream_drift_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/stream_drift_20260318/report.md)

## Retained findings

- all four cache-aware mixed-stream step manifests remain unchanged across the base run, refresh rerun, and repeated holdout surface
- `multimodal-rag-mixed-cpu` stays stable with only `-0.089%` base-to-refresh drift
- `voice-assistant-hybrid-small` stays stable with only `-0.393%` base-to-refresh drift
- the larger measured drift is concentrated in VLM steps (`+5.67%` and `+4.29%`), while the selected manifest still stays unchanged

## Why it matters for the paper

This extends the thermal/drift story beyond the Gemma1B resident-window surface:

- heterogeneous RAG and voice winners remain stable across repeated mixed-stream execution
- the main drift sensitivity in the retained mixed stream is VLM latency magnitude, not backend flip

## Verification

- `python3 -m unittest scripts.tests.test_build_stream_drift_report scripts.tests.test_generate_sm8750_cases_latex_assets -v`
- `python3 scripts/build_stream_drift_report.py --output-dir docs/reports/stream_drift_20260318`
