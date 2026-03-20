# Gemma1B CPU Cache-Resident Service

- request count: `48`
- num cpu threads: `8`
- nocache total latency ms: `1378189.1913190193`
- cold-then-warm total latency ms: `85356.36453793268`
- preloaded-warm measured total latency ms: `81625.23422998493`
- preloaded-warm total including preload ms: `86748.6130319885`
- cold-then-warm speedup vs nocache: `16.146297`
- preloaded-warm speedup vs nocache (measured only): `16.884352`
- preloaded-warm speedup vs nocache (including preload): `15.887161`

## nocache

- measured total latency ms: `1378189.1913190193`
- preload latency ms: `0.0`
- total with preload latency ms: `1378189.1913190193`
- mean request latency ms: `28712.274819146234`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28656.94451201125 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_01.log |
| 2 | 28549.373120011296 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_02.log |
| 3 | 28879.761610005517 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_03.log |
| 4 | 28685.603263002122 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_04.log |
| 5 | 28847.503708006116 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_05.log |
| 6 | 28550.08549799095 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_06.log |
| 7 | 28788.018276012735 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_07.log |
| 8 | 28856.66251098155 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_08.log |
| 9 | 28811.09323099372 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_09.log |
| 10 | 28750.85742000374 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_10.log |
| 11 | 28867.311459005577 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_11.log |
| 12 | 28791.77215800155 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_12.log |
| 13 | 28540.558890003012 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_13.log |
| 14 | 28886.524690984515 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_14.log |
| 15 | 28865.37950800266 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_15.log |
| 16 | 28796.34835800971 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_16.log |
| 17 | 28786.920360988006 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_17.log |
| 18 | 28544.008088996634 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_18.log |
| 19 | 28574.73378200666 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_19.log |
| 20 | 28614.45543298032 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_20.log |
| 21 | 28855.955182021717 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_21.log |
| 22 | 28755.68417701288 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_22.log |
| 23 | 28880.01661299495 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_23.log |
| 24 | 28858.48150899983 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_24.log |
| 25 | 28759.145068994258 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_25.log |
| 26 | 28551.266463007778 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_26.log |
| 27 | 28880.221803992754 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_27.log |
| 28 | 28752.709049993427 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_28.log |
| 29 | 28770.564745005686 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_29.log |
| 30 | 28578.913206001744 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_30.log |
| 31 | 28583.503979985835 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_31.log |
| 32 | 28772.759899002267 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_32.log |
| 33 | 28564.767743024277 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_33.log |
| 34 | 28585.29432999785 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_34.log |
| 35 | 28793.065934005426 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_35.log |
| 36 | 28569.119116000365 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_36.log |
| 37 | 28552.000510011567 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_37.log |
| 38 | 28550.792246998753 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_38.log |
| 39 | 28640.06117300596 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_39.log |
| 40 | 28586.725223984104 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_40.log |
| 41 | 28580.441252997844 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_41.log |
| 42 | 28633.59583498095 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_42.log |
| 43 | 28663.041080988478 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_43.log |
| 44 | 28791.69672500575 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_44.log |
| 45 | 28731.645574996946 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_45.log |
| 46 | 28814.434330008226 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_46.log |
| 47 | 28693.772400001762 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_47.log |
| 48 | 28795.60026800027 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/nocache/request_48.log |

## cold_then_warm

- measured total latency ms: `85356.36453793268`
- preload latency ms: `0.0`
- total with preload latency ms: `85356.36453793268`
- mean request latency ms: `1778.257594540264`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5159.46913100197 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1698.5465300094802 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1700.5089669837616 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1704.2827169934753 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_04.log |
| 5 | 1701.1213700170629 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_05.log |
| 6 | 1701.8913229985628 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_06.log |
| 7 | 1747.4517080117948 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_07.log |
| 8 | 1736.5816030069254 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_08.log |
| 9 | 1714.893625001423 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_09.log |
| 10 | 1738.9496749965474 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_10.log |
| 11 | 1758.9253959886264 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_11.log |
| 12 | 1673.9025700080674 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_12.log |
| 13 | 1714.2776899854653 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_13.log |
| 14 | 1774.4967080070637 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_14.log |
| 15 | 1701.3728180027101 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_15.log |
| 16 | 1666.7791359941475 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_16.log |
| 17 | 1677.7190809953026 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_17.log |
| 18 | 1673.5204919823445 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_18.log |
| 19 | 1737.1089679945726 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_19.log |
| 20 | 1672.4517960101366 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_20.log |
| 21 | 1698.7280379980803 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_21.log |
| 22 | 1746.670272987103 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_22.log |
| 23 | 1703.4577479935251 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_23.log |
| 24 | 1692.0941539865453 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_24.log |
| 25 | 1679.0410279936623 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_25.log |
| 26 | 1708.9492810191587 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_26.log |
| 27 | 1660.1066250004806 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_27.log |
| 28 | 1671.6610830044374 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_28.log |
| 29 | 1713.8148969970644 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_29.log |
| 30 | 1703.6076840013266 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_30.log |
| 31 | 1759.1835849743802 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_31.log |
| 32 | 1743.0364040192217 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_32.log |
| 33 | 1733.0397850018926 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_33.log |
| 34 | 1672.4318070046138 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_34.log |
| 35 | 1693.8400029903278 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_35.log |
| 36 | 1679.1907500009984 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_36.log |
| 37 | 1692.9486059816554 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_37.log |
| 38 | 1748.8152040168643 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_38.log |
| 39 | 1719.0788699954282 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_39.log |
| 40 | 1771.7391639889684 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_40.log |
| 41 | 1709.4093390041962 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_41.log |
| 42 | 1678.0652189918328 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_42.log |
| 43 | 1673.3662999758963 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_43.log |
| 44 | 1678.068515000632 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_44.log |
| 45 | 1664.3397090083454 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_45.log |
| 46 | 1653.0653549998533 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_46.log |
| 47 | 1707.2214950167108 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_47.log |
| 48 | 1747.1423129900359 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/cold_then_warm/request_48.log |

## preloaded_warm

- measured total latency ms: `81625.23422998493`
- preload latency ms: `5123.378802003572`
- total with preload latency ms: `86748.6130319885`
- mean request latency ms: `1700.525713124686`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5123.378802003572 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/preload.log |
| 1 | 1716.5471559856087 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1711.7173089936841 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1641.0151709860656 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1686.0552630096208 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_04.log |
| 5 | 1732.3115260223858 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_05.log |
| 6 | 1683.73146301019 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_06.log |
| 7 | 1676.1460579873528 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_07.log |
| 8 | 1687.4449829920195 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_08.log |
| 9 | 1744.4251239940058 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_09.log |
| 10 | 1733.0947390000802 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_10.log |
| 11 | 1774.225065979408 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_11.log |
| 12 | 1747.2054509853479 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_12.log |
| 13 | 1731.0595059825573 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_13.log |
| 14 | 1721.6141469834838 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_14.log |
| 15 | 1663.5812179883942 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_15.log |
| 16 | 1655.1639980170876 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_16.log |
| 17 | 1657.263879023958 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_17.log |
| 18 | 1701.2369880103506 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_18.log |
| 19 | 1682.4834199796896 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_19.log |
| 20 | 1686.0978960175999 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_20.log |
| 21 | 1690.4936209903099 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_21.log |
| 22 | 1698.5294269979931 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_22.log |
| 23 | 1662.5957889773417 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_23.log |
| 24 | 1704.479234002065 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_24.log |
| 25 | 1758.663497021189 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_25.log |
| 26 | 1679.2342450062279 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_26.log |
| 27 | 1703.3978110121097 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_27.log |
| 28 | 1692.6490770129021 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_28.log |
| 29 | 1689.7820519807283 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_29.log |
| 30 | 1678.4293889941182 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_30.log |
| 31 | 1688.1130329857115 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_31.log |
| 32 | 1711.8783189798705 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_32.log |
| 33 | 1696.4897029974964 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_33.log |
| 34 | 1678.0676260241307 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_34.log |
| 35 | 1731.9153990247287 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_35.log |
| 36 | 1680.5837659921963 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_36.log |
| 37 | 1742.8781810158398 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_37.log |
| 38 | 1748.4593819826841 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_38.log |
| 39 | 1693.2468400045764 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_39.log |
| 40 | 1693.31599198631 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_40.log |
| 41 | 1681.8409170082305 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_41.log |
| 42 | 1703.7453110096976 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_42.log |
| 43 | 1698.9067350223195 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_43.log |
| 44 | 1684.4729850126896 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_44.log |
| 45 | 1647.9209669923875 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_45.log |
| 46 | 1762.2793070040643 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_46.log |
| 47 | 1723.586948995944 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_47.log |
| 48 | 1666.8583150021732 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req48_20260317/logs/preloaded_warm/request_48.log |

