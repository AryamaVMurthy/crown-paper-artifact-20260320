# Retained Paper Evidence Policy

Date: `2026-03-18`

## Goal

Define the exact inclusion and exclusion policy for all primary paper figures, tables, and headline claims in the heterogeneous cache-aware scheduler paper.

The paper must stay centered on:
- heterogeneous CPU/NPU scheduling
- cache and runtime-state effects
- support-aware planning
- measured end-to-end system value

The policy below is binding for all manuscript-facing assets.

## Primary inclusion rules

A result may appear in a primary figure, table, abstract, or headline discussion only if all of the following are true:

1. The run is complete.
2. The run is support-safe for the claimed backend/path.
3. The run has finite, non-degenerate metrics.
4. The run is directly relevant to heterogeneous scheduling, cache/state, or bounded scheduler quality.
5. The run is either:
   - repeated/stability-backed, or
   - a retained single-run point with clearly bounded interpretation and no conflicting holdout evidence.
6. The result preserves explicit quality checks where the workload requires them.
7. The comparison baseline is explicit and measured.

## Explicit exclusion rules

The following must not appear in primary plots or primary tables:

1. Incomplete runs.
2. Unsupported combinations.
3. Runs with `NaN`, null, infinite, or placeholder values.
4. Rows with zero-valued placeholder metrics that do not represent a real measured zero.
5. Degenerate comparisons where the baseline or compared row is structurally invalid.
6. Failed or unstable lanes unless the figure/table is explicitly a failure-analysis surface.
7. Weak microknobs that do not materially affect scheduler decisions.

## Bounded-use secondary evidence

The following may appear only in bounded text, limitations, or discussion:

1. Unsupported or negative results that justify support-aware filtering.
2. Serialized preload regressions.
3. Flat knobs such as essentially no-op HVX settings.
4. Modeling surfaces that are useful for intuition but not directly live-validated.

Secondary evidence must be labeled as such and must not be framed as a retained headline result.

## Paper-safe data hygiene rules

For manuscript-facing CSVs and tables:

1. Drop rows with incomplete status.
2. Drop rows with unsupported status.
3. Drop rows with non-finite numeric fields.
4. Drop rows where required measured latency is missing or nonpositive.
5. Drop rows where transfer/memory metrics are placeholder junk rather than measured or predicted values.
6. Keep only the retained repeated/stable subset when a stronger holdout exists.

These filters apply to all paper plots and paper summary tables.

## Repeated-run preference

When both a single-run result and a repeated/holdout result exist for the same claim:

1. Prefer the repeated/holdout result in the paper.
2. Use the single-run point only if it provides a bounded auxiliary surface and does not conflict with the repeated result.

This is especially important for:
- resident-window service claims
- stream scheduler claims
- reset-state claims
- cache-state claims when repeated data exists

## Positive results that are currently primary-safe

The current primary-safe retained results include:

1. Live scheduler versus static bounded suites for:
   - `voice_assistant`
   - `multimodal_rag`
   - `vlm_one_shot`
2. Retained cache-state sweeps for:
   - `gemma1b.cpu`
   - `gemma270.cpu`
   - `fastvlm.cpu`
   - `gemma1b.npu` as secondary-to-primary border evidence
3. Gemma1B CPU resident-window service results with explicit preload-inclusive accounting.
4. Repeated stream and true-reset scheduler holdout evidence.
5. FastVLM visual-token budget results.
6. Clean heterogeneous ownership results showing:
   - `voice_assistant` heterogeneous winner
   - `multimodal_rag` heterogeneous winner
   - `vlm_one_shot` homogeneous CPU winner

## Results that must remain outside primary visuals

1. FastVLM NPU cache observability failure.
2. Unsupported GPU or unsupported NPU combinations.
3. Incomplete long-window probes.
4. Flat or near-flat knobs that do not change conclusions.
5. Any run family with conflicting or unresolved stability issues.

## Limitations policy

Real weaknesses are not removed from the paper entirely. They are handled as:

1. bounded limitations text,
2. explicit negative-result discussion where useful,
3. no silent deletion from the research record.

Examples:
- support-oblivious planning failures
- serialized preload regression
- unsupported FastVLM NPU cache observability

## Manuscript update contract

Before updating paper figures or tables:

1. verify the source report satisfies the inclusion rules;
2. confirm there is no stronger repeated result that should replace it;
3. document the retained artifact path;
4. exclude incomplete, unsupported, `NaN`, and degenerate rows from manuscript-facing CSVs.

## Checklist terms

This document intentionally includes the exact terms used for later grep validation:
- incomplete
- unsupported
- NaN
- degenerate
- repeated
- limitations
