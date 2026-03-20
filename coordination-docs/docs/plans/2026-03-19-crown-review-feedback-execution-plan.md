# CROWN Reviewer-Feedback Execution Plan

**Date:** 2026-03-19  
**Status:** execution in progress  
**Paper root:** `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316/main.tex`

## Goal
Close the strongest reviewer-facing gaps in CROWN without introducing unsupported claims:
- remove weak `accuracy / bounded-quality` framing from the main story
- replace symbolic paper equations with the exact deployed control objective and thresholds
- add a measured energy/power slice with explicit coverage limits
- add a conservative differentiation table against the closest prior systems
- keep the paper under 12 pages after integration

## Paper Direction
Keep one clean novelty:

`memory-state-aware runtime control for heterogeneous multimodal pipelines on SM8750`

Resident-window scheduling, sparse-horizon pruning, phase ownership, and NPU refinement are mechanisms inside that novelty, not separate headline contributions.

## Deliverables
1. `docs/reports/2026-03-19-crown-review-feedback-gap-audit.md`
2. `docs/reports/2026-03-19-crown-differentiation-table-source-log.md`
3. `docs/reports/policy_parameterization_20260319/{summary.json,report.md}`
4. `docs/reports/energy_thermal_summary_20260319/{summary.json,report.md}`
5. Updated `main.tex`
6. Rebuilt and visually checked `main.pdf`

## Task Graph
1. Audit the current paper for remaining weak `quality / prediction-error / causal` language.
2. Generate a policy-parameterization report from the deployed scheduler implementation.
3. Generate an energy/power summary from retained battery-backed runs only.
4. Build a conservative prior-work positioning log for the differentiation table.
5. Rewrite the paper around the exact control objective, exact formulas, and exact thresholds.
6. Add the differentiation table and the energy/power subsection.
7. Remove weak accuracy-centric framing from the introduction, methodology, results, and conclusion.
8. Rebuild, render key pages, and tighten layout to stay within the page budget.

## Exact Content To Add
### Policy Instantiation and Parameterization
- deployed objective:
  - `objective_ms = base_total_latency_ms - profile_benefit_ms - future_cache_benefit_ms + memory_pressure_cost_ms`
- resident-window equations:
  - reuse density
  - horizon factor
  - lease decay
  - queue / thermal / memory / age pressure
  - lease margin and action rules
- preload gate:
  - defaults
  - hard suppression rule
  - net-benefit rule
- sparse-horizon bank:
  - `21 -> 3`
  - exact winner match `1.0`
- phase-ownership bank:
  - retained rows
- NPU combo bank:
  - stage-wise baseline and best combo
- runtime overhead:
  - p50 / p95 / max decision time

### Energy / Power Evidence
- battery-backed rows only
- explicitly state `thermal_available = false` if no retained thermal-zone traces exist
- preserve coverage labels:
  - `full_workload`
  - `selected_stream_step`
  - `single_stage_probe`
- do not claim universal energy coverage

### Differentiation Table
Rows:
- DistServe
- llm.npu
- HeteroInfer
- Twill
- HaX-CoNN
- CROWN

Columns:
- app-level multimodal pipelines
- explicit runtime state
- cache / resident-window control
- phase ownership
- compact family pruning
- live phone-class closure

Allowed labels:
- `Yes`
- `Partial`
- `Not a focus`

## Explicit Removals
- remove `bounded quality` and `latency-quality` wording from the main claim
- remove `\hat{Q}` / `Q_{min}` from the objective
- remove prediction-error as a primary reported metric if it is not central
- remove any claim that the system optimizes for accuracy

## Verification Gates
- report builders must pass tests
- generated summaries must exist and be manually inspected
- paper must compile with:
  - `pdflatex`
  - `bibtex`
  - `pdflatex`
  - `pdflatex`
- rendered PDF must be checked page by page for:
  - overlap
  - out-of-bounds figures
  - large dead space
  - bad typography in tables

## Failure Conditions
- if the energy slice only has zero-valued rows, drop it from the paper
- if the page count exceeds 12, cut low-value result prose before cutting theory
- if any new paper claim cannot be traced to a generated report, remove the claim
