# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `1`
- stream length: `4`

## static_large_npu_mix

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_large_npu_mix selected manifest multimodal-rag-large for step step-001-rag-cold, and the device run failed with status error: Command failed with rc=134: adb shell 'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export ADSP_LIBRARY_PATH='"'"'/data/local/tmp/litert_matrix_20260314/runtime_clean/hexagon-v79;/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp'"'"' && export LITERT_LM_EVENT_MODE=1 && export LITERT_LM_NPU_AUX_BACKEND=cpu && export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main --backend=npu --model_path=/data/local/tmp/graphpilot_edge/Gemma3-1B-IT_q4_ekv1280_sm8750.litertlm --litert_dispatch_lib_dir=/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs --input_prompt='"'"'Caption: A man with short brown hair, dressed in a blue shirt and a dark suit
Does the caption describe a man? Reply exactly with yes or no.'"'"' --max_num_tokens=128 --max_output_tokens=4 --expected_output=yes'
See log: docs/reports/mixed_default_large_static_search_20260318/runs/run_003/static_large_npu_mix/logs/static_large_npu_mix/step-001-rag-cold/multimodal-rag-large/multimodal-rag-large_gemma_positive.log`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-large` bundle=`serial` status=`error` predicted_ms=`8475.541` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

