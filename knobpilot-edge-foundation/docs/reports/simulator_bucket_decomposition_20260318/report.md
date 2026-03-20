# Simulator Bucket Decomposition Report

- headline: Support error is zero on the retained measured bundle, scalar error is concentrated in state-sensitive FastVLM proxy and retrieval buckets, and queue/thermal pressure changes latency without changing winners.

## Error buckets

| bucket_id | sample_count | mean_latency_ape | max_latency_ape | interpretation |
| --- | --- | --- | --- | --- |
| support_feasibility | 0 |  |  | retained measured bundle already filters to feasible supported lanes |
| state_proxy | 2 | 17.582808148075507 | 20.948780139243556 | largest scalar error bucket; state-sensitive FastVLM proxy lanes dominate residual error |
| transfer_retrieval | 2 | 0.970685614622116 | 0.9881916901925362 | retrieval/transfer modeling is the next-largest bounded error bucket |
| core_stage_models | 6 | 0.5455347679743777 | 0.8651334772479534 | core STT/Gemma stage models remain relatively well behaved |

## Scenario bucket

| bucket_id | scenario_count | stable_workload_count | mean_pressure_delta_pct | interpretation |
| --- | --- | --- | --- | --- |
| pressure_sensitivity | 4 | 3 | 0.01081432960176924 | queue/thermal pressure changes latency modestly but keeps retained winners stable |

