# Live Scheduler Streams

- status: `pass`
- policy count: `4`
- failing policy count: `3`
- stream length: `3`

## scheduler_gemma1b_large_voice_only

- status: `fail`
- selection mode: `scheduler`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy scheduler_gemma1b_large_voice_only selected manifest voice-assistant-cpu-large for step step-001-voice-cold, and the device run failed with status error: Command failed with rc=134: adb shell 'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/graphpilot_edge:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/graphpilot_edge/gemma3-1b-it-int4.litertlm --input_prompt='"'"'Transcript: And so my fella
Statement: the transcript ends with fella. Is this statement true? Reply exactly with yes or no.'"'"' --max_num_tokens=64 --max_output_tokens=4 --expected_output=yes'
See log: docs/reports/gemma1b_large_voice_probe_live_20260319_seq1/logs/scheduler_gemma1b_large_voice_only/step-001-voice-cold/oracle/voice-assistant-cpu-large/voice-assistant-cpu-large_gemma_primary.log`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-cpu-large` bundle=`resident_set` status=`error` predicted_ms=`3167.5908` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_retained_voice

- status: `pass`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `1992.902`
- total regret ms: `0.0`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`696.864` measured_ms=`667.739` preload_ms=`0.0` regret_ms=`0.0` hot_before=`[]` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`670.048` preload_ms=`0.0` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-003-voice-repeat` workload=`voice_assistant` selected=`voice-assistant-hybrid-small` bundle=`serial` status=`pass` predicted_ms=`676.864` measured_ms=`655.115` preload_ms=`0.0` regret_ms=`0.0` hot_before=`['gemma270.npu']` hot_after=`['gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_large_gemma1b_npu

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_large_gemma1b_npu selected manifest voice-assistant-npu-large for step step-001-voice-cold, and the device run failed with status error: Command failed with rc=134: adb shell 'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/litert_matrix_20260314/bin:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export ADSP_LIBRARY_PATH='"'"'/data/local/tmp/litert_matrix_20260314/runtime_clean/hexagon-v79;/vendor/dsp/cdsp;/vendor/lib/rfsa/adsp;/system/lib/rfsa/adsp;/system/vendor/lib/rfsa/adsp;/dsp'"'"' && export LITERT_LM_EVENT_MODE=1 && export LITERT_LM_NPU_AUX_BACKEND=cpu && export LITERT_LM_NPU_EMBEDDER_BACKEND=cpu && export LITERT_LM_DISABLE_PROMPT_EMBEDDING_LOOKUP_MANAGER=1 && /data/local/tmp/litert_matrix_20260314/bin/litert_lm_advanced_main --backend=npu --model_path=/data/local/tmp/graphpilot_edge/Gemma3-1B-IT_q4_ekv1280_sm8750.litertlm --litert_dispatch_lib_dir=/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs --input_prompt='"'"'Transcript: And so my fella
Statement: the transcript ends with fella. Is this statement true? Reply exactly with yes or no.'"'"' --max_num_tokens=64 --max_output_tokens=4 --expected_output=yes'
See log: docs/reports/gemma1b_large_voice_probe_live_20260319_seq1/logs/static_large_gemma1b_npu/step-001-voice-cold/oracle/voice-assistant-npu-large/voice-assistant-npu-large_gemma_primary.log`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-npu-large` bundle=`serial` status=`error` predicted_ms=`4758.787` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

## static_large_gemma1b_cpu

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `0.0`
- total regret ms: `0.0`
- failure reason: `Policy static_large_gemma1b_cpu selected manifest voice-assistant-cpu-large for step step-001-voice-cold, and the device run failed with status error: Command failed with rc=134: adb shell 'cd /data/local/tmp/graphpilot_edge && export LD_LIBRARY_PATH=/data/local/tmp/graphpilot_edge:/data/local/tmp/litert_matrix_20260314/runtime_clean/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --model_path=/data/local/tmp/graphpilot_edge/gemma3-1b-it-int4.litertlm --input_prompt='"'"'Transcript: And so my fella
Statement: the transcript ends with fella. Is this statement true? Reply exactly with yes or no.'"'"' --max_num_tokens=64 --max_output_tokens=4 --expected_output=yes'
See log: docs/reports/gemma1b_large_voice_probe_live_20260319_seq1/logs/static_large_gemma1b_cpu/step-001-voice-cold/oracle/voice-assistant-cpu-large/voice-assistant-cpu-large_gemma_primary.log`

### Steps

- `step-001-voice-cold` workload=`voice_assistant` selected=`voice-assistant-cpu-large` bundle=`serial` status=`error` predicted_ms=`3167.5908` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`[]` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

