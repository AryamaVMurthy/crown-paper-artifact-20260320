# CASES LaTeX Paper Design

**Topic:** Convert the checked-in SM8750 Edge AI Lab evidence bundle into a compiled LaTeX conference-style draft with figures, tables, references, and explicit limitations.

## Recommended Approach

Use a repository-local IEEE-style LaTeX paper directory with:
- one main `main.tex` file for the narrative
- one `references.bib` with only verified citations
- generated figure assets derived from checked-in JSON/Markdown reports
- direct inclusion of local artifact-backed tables and summary metrics

## Why This Approach

- It keeps the paper reproducible from the repo instead of depending on manual figure editing.
- It lets the draft cite the exact checked-in reports that back each claim.
- It is safer than a Markdown-to-LaTeX conversion because the current paper includes many custom tables, bounded claims, and artifact-specific references that need hand-tuned layout.

## Scope

The draft should include:
- title, abstract, introduction, related work, methodology, implementation, evaluation, limitations, conclusion
- figures for FastVLM budget tradeoffs, KnobPilot workload gains, live scheduler stream comparison, and VLM warm/reset-state behavior
- tables for backend qualification, live validation, hardware sweeps, and main scheduler comparisons
- an explicit limitations/threats section preserving negative results

## Bounded Claims

- No claim of universal `CPU + GPU + NPU` parity.
- No claim of large-scale dataset closure beyond the checked-in live studies.
- No claim that cache-aware scheduling already wins broadly; preserve the flat/negative cases and the remaining stream-level mismatch.

## Output

- `docs/papers/sm8750_cases_20260316/main.tex`
- `docs/papers/sm8750_cases_20260316/references.bib`
- `docs/papers/sm8750_cases_20260316/figures/*.pdf`
- compiled `docs/papers/sm8750_cases_20260316/main.pdf`
