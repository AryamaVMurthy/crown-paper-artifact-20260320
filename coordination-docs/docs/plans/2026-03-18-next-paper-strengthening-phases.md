# Next Paper-Strengthening Phases

Date: `2026-03-18`

## Current status

The paper now has retained support for:

1. live scheduler versus strong bounded baselines
2. heterogeneous ownership winners
3. stage-level decomposition
4. cache-state sweeps
5. backend/state synthesis
6. resident-window service optimization
7. resident-window ablation
8. reset/thermal robustness synthesis
9. repeated voice reset-stream closure

The next phases should only add experiments that directly strengthen the heterogeneous/cache/scheduling claim.

## Immediate next phase

### Phase A: close the remaining repeated-state gap in multimodal RAG

Goal:
- close the only remaining repeated live-state gap in the retained matrix without broadening scope

Workloads:
- `multimodal_rag`

State regimes:
- `warm_cache`
- `true_reset` where support-safe

Deliverables:
- repeated-run backend winner report update
- p50/p95/stability table
- filtered CSV for paper assets

Reason:
- `voice_assistant` is now closed by the retained reset-heavy stream artifact, so `multimodal_rag` is the only repeated live-state hole left in the paper

## After that

### Phase B: thermal-drift expansion

Goal:
- move from profile-based thermal pressure to measured request-index drift where retained

Deliverables:
- request-index latency curves
- drift summary table
- bounded paper discussion of where long-window heat changes the scheduler region

### Phase C: NPU contention and VTCM-aware scheduling ablation

Goal:
- make NPU resource pressure a scheduler-visible systems argument instead of leaving VTCM as an isolated microknob

Deliverables:
- contention-aware versus oblivious comparison
- VTCM-aware ablation report
- retained figure/table rows only if the effect survives repeated runs

### Phase D: simulator error decomposition

Goal:
- explain ranking error by component instead of reporting only aggregate MAPE

Buckets:
- support error
- state error
- transfer/handoff error
- contention/resource error

Deliverables:
- decomposition report
- bounded simulator discussion in paper

## Paper editing rule for future phases

Only update the manuscript when a phase produces:

1. retained supported rows,
2. no incomplete or degenerate data,
3. a clearer scheduler mechanism or boundary,
4. stronger evidence than the prose or figure it would replace.

If a phase produces only weak or flat results, keep it out of primary figures and document it only as bounded negative evidence.
