# Energy and Power Summary

- measurement mode: `battery_current_voltage_only`
- thermal available: `False`
- workload rows: `1`
- stream-step rows: `3`
- stage-probe rows: `2`

The checked-in artifact exposes battery-backed energy/power only on a subset of workload, stream-step, and stage-probe runs. No comparable thermal-zone traces are emitted by the retained reports.

| scope | workload / stage | manifest / policy | latency ms | energy mJ | mean power mW | coverage |
| --- | --- | --- | ---: | ---: | ---: | --- |
| stage_probe | gemma270.cpu (cpu) | stage probe | 785.483731 | 2.888 | 3.677 | single_stage_probe |
| stage_probe | gemma270.npu (npu) | stage probe | 49.679 | 9.969 | 9.194 | single_stage_probe |
| stream_step | vlm_one_shot / step-002-vlm-after-rag | scheduler_support_cache_aware / vlm-one-shot-cpu-small | 5250.271877 | 72.217 | 13.755 | selected_stream_step |
| stream_step | vlm_one_shot / step-004-vlm-repeat | scheduler_support_cache_aware / vlm-one-shot-cpu-small | 5326.991185 | 29.213 | 5.484 | selected_stream_step |
| stream_step | vlm_one_shot / step-004-vlm-repeat | scheduler_support_cache_oblivious / vlm-one-shot-cpu-small | 5369.153878 | 73.749 | 13.736 | selected_stream_step |
| workload | vlm_one_shot | vlm-one-shot-cpu-small | 5549.830354 | 203.431 | 36.655 | full_workload |
