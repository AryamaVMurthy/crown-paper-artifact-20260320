# Live Scheduler Streams

- status: `pass`
- policy count: `1`
- failing policy count: `1`
- stream length: `4`

## static_isolated_best

- status: `fail`
- selection mode: `static`
- cache aware: `True`
- total latency ms: `8434.5484`
- total regret ms: `0.0`
- failure reason: `Policy static_isolated_best selected manifest vlm-one-shot-cpu-small for step step-002-vlm-after-rag, and the device run failed with status error: Command failed with rc=139: adb shell 'cd /data/local/tmp/vlm_phase1 && export LD_LIBRARY_PATH=/data/local/tmp/vlm_phase1:/data/local/tmp/vlm_phase1/dispatch_libs && export LITERT_LM_EVENT_MODE=1 && ./litert_lm_advanced_main --backend=cpu --vision_backend=cpu --model_path=/data/local/tmp/vlm_phase1/FastVLM-0.5B.litertlm --input_prompt='"'"'Describe the person in one sentence. [image:/data/local/tmp/vlm_phase1/image.jpg]'"'"' --max_num_tokens=384 --max_output_tokens=16 --max_visual_tokens=96 --visual_token_pruning_strategy=prompt_conditioned_v1 --benchmark=1 '
See log: docs/reports/mixed_default_sparse_search_objselect_20260318/runs/run_003/static_isolated_best/logs/static_isolated_best/step-002-vlm-after-rag/vlm-one-shot-cpu-small/vlm-one-shot-cpu-small_fastvlm_cpu.log`

### Steps

- `step-001-rag-cold` workload=`multimodal_rag` selected=`multimodal-rag-mixed-cpu` bundle=`serial` status=`pass` predicted_ms=`6794.3615` measured_ms=`8434.548402033643` preload_ms=`0.0` regret_ms=`None` hot_before=`[]` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`
- `step-002-vlm-after-rag` workload=`vlm_one_shot` selected=`vlm-one-shot-cpu-small` bundle=`serial` status=`error` predicted_ms=`4855.4896` measured_ms=`0.0` preload_ms=`0.0` regret_ms=`None` hot_before=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` hot_after=`['fastvlm.npu', 'embeddinggemma.cpu', 'gemma270.npu']` preloads=`[]` executed_preloads=`[]` skipped_preloads=`[]`

