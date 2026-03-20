# KnobPilot End To End Acceptance Report

- overall status: `pass`
- pass count: `22`
- fail count: `0`

## Checks

### stage_calibration_coverage

- status: `pass`
- expected: `['embeddinggemma.cpu', 'embeddinggemma.gpu', 'fastvlm.cpu', 'fastvlm.npu', 'gemma1b.cpu', 'gemma1b.npu', 'gemma270.cpu', 'gemma270.npu', 'whisper.cpu', 'whisper.npu']`
- observed: `['embeddinggemma.cpu', 'embeddinggemma.gpu', 'fastvlm.cpu', 'fastvlm.npu', 'gemma1b.cpu', 'gemma1b.npu', 'gemma270.cpu', 'gemma270.npu', 'whisper.cpu', 'whisper.npu']`
- detail: All expected verified stage lanes must be present in calibration samples.

### fastvlm_variant_observation_coverage

- status: `pass`
- expected: `['fastvlm.img512.tokens96.frames1', 'fastvlm.img512.tokens128.frames1', 'fastvlm.img512.tokens160.frames1', 'fastvlm.img512.tokens192.frames1', 'fastvlm.img512.tokens224.frames1', 'fastvlm.img512.tokens256.frames1']`
- observed: `['fastvlm.img512.tokens128.frames1', 'fastvlm.img512.tokens160.frames1', 'fastvlm.img512.tokens192.frames1', 'fastvlm.img512.tokens224.frames1', 'fastvlm.img512.tokens256.frames1', 'fastvlm.img512.tokens96.frames1']`
- detail: All expected FastVLM visual-token sweep variants are present.

### backend_matrix_model_coverage

- status: `pass`
- expected: `['FastVLM-0.5B', 'Gemma3-1B-IT', 'gemma-3-270m-it', 'embeddinggemma-300m retrieval', 'Whisper Tiny STT']`
- observed: `['FastVLM-0.5B', 'Gemma3-1B-IT', 'Whisper Tiny STT', 'embeddinggemma-300m retrieval', 'gemma-3-270m-it']`
- detail: The verified backend matrix includes every retained model family.

### simulator_status_scope

- status: `pass`
- expected: `calibrated_variant_holdout_or_better`
- observed: `calibrated_variant_holdout`
- detail: The measured bundle must include variant holdout evidence, not only analytic stage backtests.

### simulator_stage_verification_rows

- status: `pass`
- expected: `10`
- observed: `10`
- detail: Stage verification rows cover all retained stage lanes.

### simulator_variant_holdout_rows

- status: `pass`
- expected: `6`
- observed: `6`
- detail: The simulator holdout includes the full current FastVLM variant sweep.

### simulator_variant_best_match_rate

- status: `pass`
- expected: `1.0`
- observed: `1.0`
- detail: The best predicted FastVLM variant matches the best observed variant.

### simulator_variant_latency_mape

- status: `pass`
- expected: `<= 0.35`
- observed: `0.1744963212824348`
- detail: Leave-one-out FastVLM variant holdout stays within the current latency error budget.

### simulator_variant_top3_recall

- status: `pass`
- expected: `>= 1.0`
- observed: `1.0`
- detail: The calibrated holdout recovers the full observed FastVLM top-3 variant set.

### scored_workload_coverage

- status: `pass`
- expected: `['vlm_one_shot', 'voice_assistant', 'multimodal_rag']`
- observed: `['multimodal_rag', 'vlm_one_shot', 'voice_assistant']`
- detail: All retained workloads have selected manifests and scores.

### selected_manifests_fully_calibrated

- status: `pass`
- expected: `3`
- observed: `3`
- detail: Each selected workload manifest remains fully calibrated with no analytic-only stage fallback.

### workload_comparison_coverage

- status: `pass`
- expected: `3`
- observed: `3`
- detail: Each retained workload has a before/after comparison row.

### workload_comparison_sanity

- status: `pass`
- expected: `{'all_failure_counts_zero': True, 'all_speedups_positive': True}`
- observed: `{'all_failure_counts_zero': True, 'all_speedups_positive': True}`
- detail: Workload comparisons keep positive speedup math and zero counted failures.

### workload_comparison_evidence_binding

- status: `pass`
- expected: `3`
- observed: `3`
- detail: Every retained workload comparison is composed from measured stage evidence and exposes its provenance sources.

### scheduler_robustness_scenarios

- status: `pass`
- expected: `4`
- observed: `4`
- detail: The measured bundle includes the four configured robustness scenarios.

### autoresearch_loop_budget

- status: `pass`
- expected: `25`
- observed: `25`
- detail: The bounded autoresearch ledger preserves the requested minimum 25 loops.

### autoresearch_measurement_required_budget

- status: `pass`
- expected: `0`
- observed: `0`
- detail: The current repo-seeded measured run stays evidence-backed for every bounded loop.

### autoresearch_evidence_binding

- status: `pass`
- expected: `0`
- observed: `0`
- detail: Every non-paused autoresearch loop cites explicit evidence in idea, experiment, and implementation delta.

### interval_schedule_loop_budget

- status: `pass`
- expected: `25`
- observed: `25`
- detail: The 10-minute interval schedule preserves the requested minimum 25 loops.

### interval_schedule_measurement_required_budget

- status: `pass`
- expected: `0`
- observed: `0`
- detail: The current interval schedule remains evidence-backed for every scheduled loop.

### interval_schedule_evidence_binding

- status: `pass`
- expected: `0`
- observed: `0`
- detail: Every scheduled research loop cites explicit evidence in idea, experiment, and implementation delta.

### interval_schedule_spacing

- status: `pass`
- expected: `10`
- observed: `10`
- detail: Scheduled interval timestamps stay aligned to the configured minute spacing.
