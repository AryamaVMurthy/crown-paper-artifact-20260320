# Preload Gate Sweep

- trace count: `6`
- config count: `1500`
- best speedup: `1.716599`
- policy-group count: `2`
- best config by policy id: `{'scheduler_support_warmset_budgeted': {'preload_min_queue_depth': 1, 'preload_min_thermal_headroom': 0.0, 'preload_min_net_benefit_ms': 0.0, 'preload_cost_threshold_ratio': 0.0, 'preload_min_warm_value_ms': 0.0, 'execute_preloads': True}, 'scheduler_support_warmset_preload': {'preload_min_queue_depth': 1, 'preload_min_thermal_headroom': 0.0, 'preload_min_net_benefit_ms': 0.0, 'preload_cost_threshold_ratio': 0.0, 'preload_min_warm_value_ms': 0.0, 'execute_preloads': True}}`

| policy id | baseline ms | counterfactual ms | speedup | suppressed preloads |
| --- | ---: | ---: | ---: | ---: |
| scheduler_support_warmset_budgeted | 12652.533 | 3900.579 | 3.243758 | 1 |
| scheduler_support_warmset_budgeted | 12485.763 | 3860.64 | 3.234117 | 1 |
| scheduler_support_warmset_budgeted | 3910.161 | 3910.161 | 1.0 | 1 |
| scheduler_support_warmset_preload | 12520.675 | 3884.496 | 3.223243 | 1 |
| scheduler_support_warmset_preload | 37798.039979 | 28566.585642 | 1.323156 | 2 |
| scheduler_support_warmset_preload | 45284.24455 | 28492.858313 | 1.589319 | 2 |
