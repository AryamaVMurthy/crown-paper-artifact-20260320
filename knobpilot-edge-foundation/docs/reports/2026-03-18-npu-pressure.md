# March 18, 2026 Bounded NPU-Pressure Avoidance

## What changed

I promoted the retained multimodal ownership, measured-bundle comparison, and mixed-stream pressure artifacts into a bounded NPU-pressure report:

- [npu_pressure_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/npu_pressure_20260318/report.md)

## Retained findings

- the live baseline winner for `multimodal_rag` remains `multimodal-rag-mixed-cpu` with backend pattern `npu->cpu->npu`
- the measured bundle shows this mixed CPU retrieval path beating the more accelerator-heavy `multimodal-rag-mixed-gpu` by `1.249x`
- the same `multimodal-rag-mixed-cpu` path stays stable under repeated mixed-stream pressure

## Boundary

This is bounded NPU-pressure avoidance evidence, not a standalone concurrent accelerator contention microbenchmark. It is still useful for the paper because it shows the scheduler should not maximize accelerator use blindly when the retained mixed CPU helper path is consistently better and more stable.

## Verification

- `python3 -m unittest scripts.tests.test_build_npu_pressure_report scripts.tests.test_generate_sm8750_cases_latex_assets -v`
- `python3 scripts/build_npu_pressure_report.py --output-dir docs/reports/npu_pressure_20260318`
