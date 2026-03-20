# KnobPilot End To End Acceptance Report

- overall status: `pass`
- pass count: `31`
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

### live_device_holdout_run_budget

- status: `pass`
- expected: `>= 2`
- observed: `2`
- detail: The repeated live-device holdout includes at least two sequential runs.

### live_device_holdout_run_passes

- status: `pass`
- expected: `['pass', 'pass']`
- observed: `['pass', 'pass']`
- detail: Every repeated live-device run finished successfully.

### live_device_holdout_workload_stability

- status: `pass`
- expected: `all workloads all_pass=true and stable_output=true`
- observed: `[{'workload_id': 'multimodal_rag', 'all_pass': True, 'stable_output': True}, {'workload_id': 'vlm_one_shot', 'all_pass': True, 'stable_output': True}, {'workload_id': 'voice_assistant', 'all_pass': True, 'stable_output': True}]`
- detail: Repeated live-device workload outputs remain stable across the holdout runs.

### live_device_holdout_workload_semantic_passes

- status: `pass`
- expected: `all workloads all_semantic_pass=true`
- observed: `[{'workload_id': 'multimodal_rag', 'all_semantic_pass': True, 'semantic_pass_count': 2}, {'workload_id': 'vlm_one_shot', 'all_semantic_pass': True, 'semantic_pass_count': 2}, {'workload_id': 'voice_assistant', 'all_semantic_pass': True, 'semantic_pass_count': 2}]`
- detail: Repeated live-device workload reports remain semantically valid across the holdout runs.

### live_device_holdout_stage_probe_stability

- status: `pass`
- expected: `all stage probes all_pass=true and stable_output=true`
- observed: `[{'stage_id': 'embeddinggemma.cpu', 'all_pass': True, 'stable_output': True}, {'stage_id': 'embeddinggemma.gpu', 'all_pass': True, 'stable_output': True}, {'stage_id': 'fastvlm.npu', 'all_pass': True, 'stable_output': True}, {'stage_id': 'gemma270.cpu', 'all_pass': True, 'stable_output': True}, {'stage_id': 'gemma270.npu', 'all_pass': True, 'stable_output': True}, {'stage_id': 'whisper.cpu', 'all_pass': True, 'stable_output': True}, {'stage_id': 'whisper.npu', 'all_pass': True, 'stable_output': True}]`
- detail: Repeated live-device stage probes remain stable across the holdout runs.

### live_device_holdout_quality_suite_stability

- status: `pass`
- expected: `all quality cases all_pass=true and stable_output=true`
- observed: `[{'case_id': 'multimodal_rag.caption_mentions_dog', 'all_pass': True, 'stable_output': True}, {'case_id': 'multimodal_rag.caption_mentions_man', 'all_pass': True, 'stable_output': True}, {'case_id': 'multimodal_rag.vision_encoder_hardware', 'all_pass': True, 'stable_output': True}, {'case_id': 'vlm_one_shot.caption_mentions_dog', 'all_pass': True, 'stable_output': True}, {'case_id': 'vlm_one_shot.caption_mentions_man', 'all_pass': True, 'stable_output': True}, {'case_id': 'vlm_one_shot.caption_mentions_suit', 'all_pass': True, 'stable_output': True}, {'case_id': 'vlm_one_shot.caption_shirt_color', 'all_pass': True, 'stable_output': True}, {'case_id': 'voice_assistant.contains_begin', 'all_pass': True, 'stable_output': True}, {'case_id': 'voice_assistant.statement_ends_with_fella', 'all_pass': True, 'stable_output': True}]`
- detail: Repeated live-device quality-suite cases remain stable across the holdout runs.

### live_device_holdout_gqa_slice_stability

- status: `pass`
- expected: `all GQA slice cases all_pass=true and stable_output=true`
- observed: `[{'case_id': 'gqa.001017606', 'all_pass': True, 'stable_output': True}, {'case_id': 'gqa.07429187', 'all_pass': True, 'stable_output': True}, {'case_id': 'gqa.10579961', 'all_pass': True, 'stable_output': True}, {'case_id': 'gqa.11734253', 'all_pass': True, 'stable_output': True}, {'case_id': 'gqa.16648936', 'all_pass': True, 'stable_output': True}]`
- detail: Repeated live-device GQA slice cases remain stable across the holdout runs.

### live_device_holdout_gqa_study_minimum_accuracy

- status: `pass`
- expected: `{'status': 'pass', 'accuracy_min': '>= 0.55'}`
- observed: `{'status': 'pass', 'accuracy_min': 0.6, 'accuracy_mean': 0.6, 'minimum_accuracy': 0.55}`
- detail: Repeated live-device GQA study runs stay above the measured minimum accuracy floor.

### live_device_holdout_gqa_study_stability

- status: `pass`
- expected: `all GQA study cases stable_output=true and stable_correctness=true`
- observed: `[{'case_id': 'gqa_study.001017606', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.00581491', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.00803712', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.01109414', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.02112498', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.02497729', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.02813110', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.03993870', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.06460482', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.07429187', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.07877676', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.10579961', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.11734253', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.12278875', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.12603227', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.13326990', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.14146980', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.14195512', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.16648936', 'stable_output': True, 'stable_correctness': True}, {'case_id': 'gqa_study.18396952', 'stable_output': True, 'stable_correctness': True}]`
- detail: Repeated live-device GQA study cases remain output-stable and correctness-stable across the holdout runs.
