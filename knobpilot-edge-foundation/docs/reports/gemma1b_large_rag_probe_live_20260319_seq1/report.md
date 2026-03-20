# Live Scheduler Streams

- status: `pass`
- policy count: `3`
- failing policy count: `1`
- stream length: `3`

## scheduler_gemma1b_large_rag_probe

- status: `pass`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `19352.7117`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`resident_set` status=`pass` predicted_ms=`6794.3615` measured_ms=`6525.661437962682` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-rag-repeat` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`resident_set` status=`pass` predicted_ms=`6612.2516` measured_ms=`6438.039820004808` preload_ms=`0.0` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-rag-repeat` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`resident_set` status=`pass` predicted_ms=`6612.2516` measured_ms=`6389.010467988269` preload_ms=`0.0` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_retained_rag

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `19098.3152`
- total regret ms: `0.0`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`pass` predicted_ms=`6794.3615` measured_ms=`6349.255716995067` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-rag-repeat` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`pass` predicted_ms=`6612.2516` measured_ms=`6350.126765987259` preload_ms=`0.0` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-rag-repeat` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`pass` predicted_ms=`6612.2516` measured_ms=`6398.932724011656` preload_ms=`0.0` regret_ms=`0.0` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_large_gemma1b_rag

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_large_gemma1b_rag selected manifest multimodal-rag-large for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell 'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export ADSP_LIBRARY_PATH='"'"'/data/local/tmp/litert_matrix_20260314/runtime_clean/hexagon-v79;/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp'"'"' && export LITERT_LM_EVENT_MODE=1 && export LITERT_LM_NPU_AUX_BACKEND=cpu && export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main --backend=npu --model_path=/data/local/tmp/graphpilot_edge/Gemma3-1B-IT_q4_ekv1280_sm8750.litertlm --litert_dispatch_lib_dir=/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs --input_prompt='"'"'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit
Does the caption describe a man? Reply exactly with yes or no.'"'"' --max_num_tokens=128 --max_output_tokens=4 --expected_output=yes'
See log: docs/reports/gemma1b_large_rag_probe_live_20260319_seq1/logs/static_large_gemma1b_rag/step-001-rag-cold/oracle/multimodal-rag-large/multimodal-rag-large_gemma_positive.log`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-large` bundle=`serial` status=`error` predicted_ms=`8475.541` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

