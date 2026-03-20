# Live Scheduler Streams

- status: `pass`
- policy count: `6`
- failing policy count: `6`
- stream length: `3`

## scheduler_support_cache_aware

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_aware selected manifest multimodal-rag-mixed-cpu for step step-001-rag-cold, and the device run failed with status error: adb push failed: src=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/third_party/litert/tflite/experimental/acceleration/mini_benchmark/data/person_192_192_3.jpeg dst=/data/local/tmp/vlm_phase1/image.jpg stderr=`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`error` predicted_ms=`6794.3615` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_warmset_preload

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_warmset_preload selected manifest multimodal-rag-mixed-cpu for step step-001-rag-cold, and the device run failed with status error: adb push failed: src=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/third_party/litert/tflite/experimental/acceleration/mini_benchmark/data/person_192_192_3.jpeg dst=/data/local/tmp/vlm_phase1/image.jpg stderr=`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`error` predicted_ms=`6794.3615` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_warmset_budgeted

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_warmset_budgeted selected manifest multimodal-rag-mixed-cpu for step step-001-rag-cold, and the device run failed with status error: adb push failed: src=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/third_party/litert/tflite/experimental/acceleration/mini_benchmark/data/person_192_192_3.jpeg dst=/data/local/tmp/vlm_phase1/image.jpg stderr=`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`error` predicted_ms=`6794.3615` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_cache_oblivious

- status: `fail`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_cache_oblivious selected manifest multimodal-rag-mixed-cpu for step step-001-rag-cold, and the device run failed with status error: adb push failed: src=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/third_party/litert/tflite/experimental/acceleration/mini_benchmark/data/person_192_192_3.jpeg dst=/data/local/tmp/vlm_phase1/image.jpg stderr=`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`error` predicted_ms=`6794.3615` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## scheduler_support_oblivious

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: adb push failed: src=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/third_party/litert/tflite/experimental/acceleration/mini_benchmark/data/person_192_192_3.jpeg dst=/data/local/tmp/vlm_phase1/image.jpg stderr=`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-cpu` bundle=`serial` status=`error` predicted_ms=`6284.2431` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_isolated_best

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_isolated_best selected manifest multimodal-rag-mixed-cpu for step step-001-rag-cold, and the device run failed with status error: adb push failed: src=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/third_party/litert/tflite/experimental/acceleration/mini_benchmark/data/person_192_192_3.jpeg dst=/data/local/tmp/vlm_phase1/image.jpg stderr=`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`error` predicted_ms=`6794.3615` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

