# Gemma270 NPU Graph Priority Sweep

- baseline graph_priority: `default`
- best graph_priority: `default`
- best latency ms: `49.498`
- best speedup vs baseline: `1.000000`

| graph_priority | status | latency_ms | response_text | log_path |
| --- | --- | --- | --- | --- |
| default | pass | 49.498 | OK | docs/reports/gemma270_npu_graph_priority_sweep_20260316/logs/gemma270_npu_graph_priority_default.log |
| low | pass | 52.399 | OK | docs/reports/gemma270_npu_graph_priority_sweep_20260316/logs/gemma270_npu_graph_priority_low.log |
| normal | pass | 55.205 | OK | docs/reports/gemma270_npu_graph_priority_sweep_20260316/logs/gemma270_npu_graph_priority_normal.log |
| normal_high | pass | 52.329 | OK | docs/reports/gemma270_npu_graph_priority_sweep_20260316/logs/gemma270_npu_graph_priority_normal_high.log |
| high | pass | 53.108 | OK | docs/reports/gemma270_npu_graph_priority_sweep_20260316/logs/gemma270_npu_graph_priority_high.log |
