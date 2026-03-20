# Sparse Horizon Family Selector

Date: 2026-03-19

This report records the backed result for the sparse-horizon paired-family selector.

## Result

- Valid paired traces: `24`
- Cache-aware wins: `20`
- Warmset-preload wins: `4`
- Selected policy: `scheduler_support_cache_aware`
- Sparse profile families: `3`
- Full profile families: `21`
- Profile-family reduction ratio: `7.0`
- Exact winner match rate in the sparse-controller bank: `1.0`
- Aggregate speedup of cache-aware vs warmset-preload: `1.402295x`
- Aggregate speedup of the selected policy vs warmset-preload: `1.402295x`

## Invalid Reports Skipped

Three paired reports were skipped because they contained non-positive policy latencies from failing device runs:

- `live_scheduler_streams_rag_repeat_hot_20260318/runs/run_001`
- `live_scheduler_streams_rag_repeat_hot_20260318/runs/run_002`
- `live_scheduler_streams_rag_repeat_hot_20260318/runs/run_003`

## Interpretation

The sparse family selector is not trying to predict a warmset-preload winner. The backed dominant family in this paired set is cache-aware, and the sparse-controller bank compresses the profile-family space from `21` to `3` while preserving the exact winner on the retained calibration set.

The result is same-direction with the paper’s core claim:
- cache residency still dominates
- resident-window control remains the main lever
- preload-only policies are not the dominant family on the valid paired trace set

