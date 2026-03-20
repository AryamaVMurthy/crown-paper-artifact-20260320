# Resident-Window Ablation Report

- row count: `8`
- dominant policy: `cold_then_warm`
- all rows agree: `True`

| request_count | num_cpu_threads | nocache_total_latency_ms | cold_then_warm_total_latency_ms | preloaded_warm_total_with_preload_latency_ms | recommended_policy | recommended_speedup_vs_nocache | recommendation_note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 |  | 114543.8847829646 | 10416.249828005675 | 12053.152345004492 | cold_then_warm | 10.996652986854818 | lazy warm-window open beats serialized preload on retained measured latency |
| 8 | 8 | 229450.6109089998 | 16890.544030000456 | 18738.17833396606 | cold_then_warm | 13.58456012437828 | lazy warm-window open beats serialized preload on retained measured latency |
| 12 | 8 | 344060.81280997023 | 23820.42396705947 | 25463.415025937138 | cold_then_warm | 14.443941605983225 | lazy warm-window open beats serialized preload on retained measured latency |
| 16 | 8 | 459099.5261000644 | 30653.26847700635 | 32272.61323403218 | cold_then_warm | 14.977180213080521 | lazy warm-window open beats serialized preload on retained measured latency |
| 24 | 8 | 688657.0239730354 | 44309.2120620131 | 46140.5751320126 | cold_then_warm | 15.542073350553451 | lazy warm-window open beats serialized preload on retained measured latency |
| 32 | 8 | 919269.8842279497 | 57963.06743696914 | 59783.59168599127 | cold_then_warm | 15.859579640563236 | lazy warm-window open beats serialized preload on retained measured latency |
| 48 | 8 | 1378189.1913190193 | 85356.36453793268 | 86748.6130319885 | cold_then_warm | 16.146296749863886 | lazy warm-window open beats serialized preload on retained measured latency |
| 64 | 8 | 1838891.1438389332 | 113317.07118704799 | 114572.5911789923 | cold_then_warm | 16.227838617568473 | lazy warm-window open beats serialized preload on retained measured latency |

