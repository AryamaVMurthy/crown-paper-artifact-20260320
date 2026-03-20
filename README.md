# CROWN Paper Artifact

This repository is the artifact package for the CROWN paper:

`CROWN: Cache-Resident Orchestration for Workloads oN Heterogeneous Mobile SoCs`

It packages the paper source, generated figures, scheduler/runtime code, evaluation code, tests, benchmark surfaces, measured reports, and coordination documents used to produce the paper and its supporting experimental evidence.

## Layout

- `knobpilot-edge-foundation/`
  - primary codebase and experiment workspace
  - paper source and PDF under `docs/papers/sm8750_cases_20260316/`
  - measured reports under `docs/reports/`
  - benchmark inputs and logs under `benchmarks/`
- `coordination-docs/`
  - planning and reporting documents from the coordination workspace

## Important Note

This GitHub-ready repository excludes a small set of oversized files that exceed normal GitHub file-size limits. Those files are included in the complete local archive described in `ARTIFACT_MANIFEST.md`.

## Primary Entry Points

- Paper source: `knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex`
- Paper PDF: `knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.pdf`
- Scheduler: `knobpilot-edge-foundation/scheduler/planner.py`
- Runtime state definitions: `knobpilot-edge-foundation/executor/manifests.py`
- Simulator: `knobpilot-edge-foundation/simulator/model.py`
- Live scheduler harness: `knobpilot-edge-foundation/eval/live_scheduler_streams.py`

