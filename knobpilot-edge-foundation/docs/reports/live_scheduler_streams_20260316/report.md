# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `1`
- stream length: `4`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `17138.1182`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` status=`pass` predicted_ms=`6794.3615` measured_ms=`6390.810837002485` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`4968.539323002915` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`670.692` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5108.0759939941345` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `17466.4216`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` status=`pass` predicted_ms=`6794.3615` measured_ms=`6385.836909996312` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5193.060813995544` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`650.905` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5236.618828988867` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`

## scheduler_support_oblivious

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell 'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt='"'"'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit
Does the caption describe a dog? Reply exactly with yes or no.'"'"' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no'
See log: docs/reports/live_scheduler_streams_20260316/logs/scheduler_support_oblivious/step-001-rag-cold/oracle/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-cpu` status=`error` predicted_ms=`6284.2431` measured_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `17616.8862`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` status=`pass` predicted_ms=`6794.3615` measured_ms=`6401.459611987602` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5241.165194995119` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`651.006` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`5012.6423` measured_ms=`5323.25544100604` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`

