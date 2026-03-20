# Gemma1B CPU Cache-Resident Service

- request count: `32`
- num cpu threads: `8`
- nocache total latency ms: `919269.8842279497`
- cold-then-warm total latency ms: `57963.06743696914`
- preloaded-warm measured total latency ms: `54570.01046999358`
- preloaded-warm total including preload ms: `59783.59168599127`
- cold-then-warm speedup vs nocache: `15.859580`
- preloaded-warm speedup vs nocache (measured only): `16.845697`
- preloaded-warm speedup vs nocache (including preload): `15.376625`

## nocache

- measured total latency ms: `919269.8842279497`
- preload latency ms: `0.0`
- total with preload latency ms: `919269.8842279497`
- mean request latency ms: `28727.183882123427`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28877.028702001553 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_01.log |
| 2 | 28715.789496985963 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_02.log |
| 3 | 28769.345065986272 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_03.log |
| 4 | 28743.295446998673 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_04.log |
| 5 | 28784.343655017437 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_05.log |
| 6 | 28905.881684011547 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_06.log |
| 7 | 28764.715781988343 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_07.log |
| 8 | 28562.468130985508 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_08.log |
| 9 | 28813.493544002995 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_09.log |
| 10 | 28572.29714197456 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_10.log |
| 11 | 28760.918760992354 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_11.log |
| 12 | 28538.47901400877 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_12.log |
| 13 | 28757.66282301629 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_13.log |
| 14 | 28833.964099001605 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_14.log |
| 15 | 28556.185188994277 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_15.log |
| 16 | 28756.006641022395 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_16.log |
| 17 | 28550.199887977215 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_17.log |
| 18 | 28665.436157985823 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_18.log |
| 19 | 28567.045597010292 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_19.log |
| 20 | 28875.812969985418 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_20.log |
| 21 | 28771.957738004858 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_21.log |
| 22 | 28729.718369984766 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_22.log |
| 23 | 28772.335747024044 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_23.log |
| 24 | 28610.456818016246 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_24.log |
| 25 | 28778.694326989353 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_25.log |
| 26 | 28790.33688499476 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_26.log |
| 27 | 28764.017798006535 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_27.log |
| 28 | 28732.46008498245 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_28.log |
| 29 | 28786.097926000366 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_29.log |
| 30 | 28796.41512699891 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_30.log |
| 31 | 28778.64476700779 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_31.log |
| 32 | 28588.378849992296 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/nocache/request_32.log |

## cold_then_warm

- measured total latency ms: `57963.06743696914`
- preload latency ms: `0.0`
- total with preload latency ms: `57963.06743696914`
- mean request latency ms: `1811.3458574052856`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5187.325446982868 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1749.9778360070195 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1744.9091709859204 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1642.336292017717 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_04.log |
| 5 | 1680.9786949888803 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_05.log |
| 6 | 1706.0360070026945 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_06.log |
| 7 | 1654.4201069918927 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_07.log |
| 8 | 1700.3774850163609 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_08.log |
| 9 | 1740.08842400508 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_09.log |
| 10 | 1764.7003559977747 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_10.log |
| 11 | 1671.2366879801266 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_11.log |
| 12 | 1669.9115410156082 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_12.log |
| 13 | 1664.4923980056774 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_13.log |
| 14 | 1678.2079740078188 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_14.log |
| 15 | 1735.7347619836219 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_15.log |
| 16 | 1756.2879160104785 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_16.log |
| 17 | 1646.5915910084732 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_17.log |
| 18 | 1692.0394570042845 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_18.log |
| 19 | 1756.982496008277 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_19.log |
| 20 | 1753.8174049986992 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_20.log |
| 21 | 1683.9815590064973 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_21.log |
| 22 | 1656.3020790053997 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_22.log |
| 23 | 1675.8971090021078 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_23.log |
| 24 | 1754.3118569883518 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_24.log |
| 25 | 1736.3791699754074 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_25.log |
| 26 | 1680.2667059819214 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_26.log |
| 27 | 1693.7399589805864 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_27.log |
| 28 | 1737.06602799939 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_28.log |
| 29 | 1670.8640930010006 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_29.log |
| 30 | 1696.1088020179886 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_30.log |
| 31 | 1657.7480919950176 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_31.log |
| 32 | 1723.9499349961989 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/cold_then_warm/request_32.log |

## preloaded_warm

- measured total latency ms: `54570.01046999358`
- preload latency ms: `5213.581215997692`
- total with preload latency ms: `59783.59168599127`
- mean request latency ms: `1705.3128271872993`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5213.581215997692 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/preload.log |
| 1 | 1742.8204570023809 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1710.4046949825715 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1737.6437119964976 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1710.1657199964393 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_04.log |
| 5 | 1754.6348570031114 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_05.log |
| 6 | 1687.804420973407 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_06.log |
| 7 | 1670.4765890026465 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_07.log |
| 8 | 1675.9769000054803 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_08.log |
| 9 | 1720.2592510147952 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_09.log |
| 10 | 1759.0758840087801 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_10.log |
| 11 | 1665.3333819995169 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_11.log |
| 12 | 1728.8624230131973 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_12.log |
| 13 | 1668.8563020143192 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_13.log |
| 14 | 1739.4377220189199 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_14.log |
| 15 | 1670.774728001561 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_15.log |
| 16 | 1691.506891977042 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_16.log |
| 17 | 1791.9382590043824 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_17.log |
| 18 | 1773.4549529850483 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_18.log |
| 19 | 1686.44068800495 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_19.log |
| 20 | 1722.4305809941143 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_20.log |
| 21 | 1679.6925950038712 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_21.log |
| 22 | 1698.3410760003608 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_22.log |
| 23 | 1675.982472981559 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_23.log |
| 24 | 1694.1334400034975 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_24.log |
| 25 | 1689.0391380002256 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_25.log |
| 26 | 1726.1250620067585 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_26.log |
| 27 | 1741.3954910007305 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_27.log |
| 28 | 1678.4002159838565 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_28.log |
| 29 | 1686.591761012096 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_29.log |
| 30 | 1661.2473190180026 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_30.log |
| 31 | 1657.0738479786087 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_31.log |
| 32 | 1673.6896350048482 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/logs/preloaded_warm/request_32.log |

