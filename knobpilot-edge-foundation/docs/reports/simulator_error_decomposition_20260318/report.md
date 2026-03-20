# Simulator Error Decomposition Report

- variant best-match rate: `1.0`
- variant top-3 recall: `1.0`
- variant latency MAPE: `0.1744963212824348`
- stage latency MAPE: `4.038019613324152`
- stage memory MAPE: `0.5474547726408432`
- stable scenario winners: `3/3` workloads across `4` scenarios
- preserved workload-comparison directions: `3/3`
- conclusion: Variant ranking is strong and scenario winners are stable, while scalar stage error is concentrated in FastVLM live-workload proxy stages and retrieval-stage modeling.

## Stage groups

| group_id | source_family | sample_count | mean_latency_ape | max_latency_ape | mean_memory_ape |
| --- | --- | --- | --- | --- | --- |
| embeddinggemma | litert_matrix | 2 | 0.970685614622116 | 0.9881916901925362 |  |
| fastvlm | live_workload_proxy | 2 | 17.582808148075507 | 20.948780139243556 |  |
| gemma | litert_matrix | 4 | 0.6034698732292059 | 0.8651334772479534 | 0.5474547726408432 |
| whisper | stt_matrix | 2 | 0.4296645574647216 | 0.48822429906542053 |  |

## Source groups

| group_id | source_family | sample_count | mean_latency_ape | max_latency_ape | mean_memory_ape |
| --- | --- | --- | --- | --- | --- |
| litert_matrix | litert_matrix | 6 | 0.7258751203601759 | 0.9881916901925362 | 0.5474547726408432 |
| live_workload_proxy | live_workload_proxy | 2 | 17.582808148075507 | 20.948780139243556 |  |
| stt_matrix | stt_matrix | 2 | 0.4296645574647216 | 0.48822429906542053 |  |

