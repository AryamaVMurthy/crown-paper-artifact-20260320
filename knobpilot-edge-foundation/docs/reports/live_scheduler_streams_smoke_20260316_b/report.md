# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `1`
- stream length: `4`

## scheduler_support_cache_aware

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `18347.1463`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` status=`pass` predicted_ms=`6794.3615` measured_ms=`6379.769469994425` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` status=`pass` predicted_ms=`265.9214` measured_ms=`5616.544859003625` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`663.417` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'whisper.cpu']`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-npu-small` status=`pass` predicted_ms=`265.9214` measured_ms=`5687.415018008323` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'whisper.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'whisper.cpu']`

## scheduler_support_cache_oblivious

- status: `pass`
- selection mode: `scheduler`
- cache aware: `False`
- total latency ms: `17100.9355`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` status=`pass` predicted_ms=`6794.3615` measured_ms=`6314.642758992684` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5018.127428003936` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`696.864` measured_ms=`642.976` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu', 'whisper.cpu']`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5125.189313010196` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu', 'whisper.cpu']`

## scheduler_support_oblivious

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_support_oblivious selected manifest multimodal-rag-cpu for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell 'cd /data/local/tmp/litert_matrix_20260314 && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./bin/litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/litert_matrix_20260314/models/gemma3-270m-it-q8.litertlm --input_prompt='"'"'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit
Does the caption describe a dog? Reply exactly with yes or no.'"'"' --max_num_tokens=128 --max_output_tokens=4 --expected_output=no'
See log: docs/reports/live_scheduler_streams_smoke_20260316_b/logs/scheduler_support_oblivious/step-001-rag-cold/multimodal-rag-cpu/multimodal-rag-cpu_gemma_negative.log`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-cpu` status=`error` predicted_ms=`6284.2431` measured_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]`

## static_isolated_best

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `17509.3618`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` status=`pass` predicted_ms=`6794.3615` measured_ms=`6399.820111004282` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`4855.4896` measured_ms=`5209.0560869983165` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']`
- `step-003-voice-after-vlm` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` status=`pass` predicted_ms=`676.864` measured_ms=`659.219` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu', 'whisper.cpu']`
- `step-004-vlm-repeat` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` status=`pass` predicted_ms=`336.8885` measured_ms=`5241.266618002555` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu', 'whisper.cpu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu', 'fastvlm.cpu', 'whisper.cpu']`

