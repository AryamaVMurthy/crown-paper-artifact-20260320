# Gemma1B CPU Cache-Resident Service

- request count: `64`
- num cpu threads: `8`
- nocache total latency ms: `1838891.1438389332`
- cold-then-warm total latency ms: `113317.07118704799`
- preloaded-warm measured total latency ms: `109382.28264899226`
- preloaded-warm total including preload ms: `114572.5911789923`
- cold-then-warm speedup vs nocache: `16.227839`
- preloaded-warm speedup vs nocache (measured only): `16.811600`
- preloaded-warm speedup vs nocache (including preload): `16.050009`

## nocache

- measured total latency ms: `1838891.1438389332`
- preload latency ms: `0.0`
- total with preload latency ms: `1838891.1438389332`
- mean request latency ms: `28732.67412248333`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 28606.499978981446 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_01.log |
| 2 | 28709.775605006143 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_02.log |
| 3 | 28563.14162199851 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_03.log |
| 4 | 28785.969426011434 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_04.log |
| 5 | 28622.934306011302 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_05.log |
| 6 | 28796.799242991256 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_06.log |
| 7 | 28883.882257010555 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_07.log |
| 8 | 28562.499464984285 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_08.log |
| 9 | 28656.706628011307 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_09.log |
| 10 | 28734.46717800107 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_10.log |
| 11 | 28639.81244401657 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_11.log |
| 12 | 28613.401593000162 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_12.log |
| 13 | 28801.715303008677 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_13.log |
| 14 | 28569.44768599351 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_14.log |
| 15 | 28826.622026012046 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_15.log |
| 16 | 28788.046116009355 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_16.log |
| 17 | 28745.67868397571 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_17.log |
| 18 | 28781.96500299964 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_18.log |
| 19 | 28822.284823982045 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_19.log |
| 20 | 28785.05014500115 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_20.log |
| 21 | 28809.390298993094 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_21.log |
| 22 | 28575.17660901067 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_22.log |
| 23 | 28598.004450002918 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_23.log |
| 24 | 28600.034925009822 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_24.log |
| 25 | 28580.234707013005 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_25.log |
| 26 | 28859.199847996933 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_26.log |
| 27 | 28582.099868974183 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_27.log |
| 28 | 28898.588975978782 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_28.log |
| 29 | 28879.516129003605 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_29.log |
| 30 | 28600.80397001002 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_30.log |
| 31 | 28757.674747001147 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_31.log |
| 32 | 28787.261080025928 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_32.log |
| 33 | 28871.952157991473 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_33.log |
| 34 | 28580.062021996127 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_34.log |
| 35 | 28825.92882300378 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_35.log |
| 36 | 28613.298663985915 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_36.log |
| 37 | 28591.32913200301 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_37.log |
| 38 | 28582.766052975785 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_38.log |
| 39 | 28809.411205991637 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_39.log |
| 40 | 28711.790747998748 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_40.log |
| 41 | 28695.121611992363 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_41.log |
| 42 | 28807.04011200578 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_42.log |
| 43 | 28608.34381400491 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_43.log |
| 44 | 28699.71742198686 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_44.log |
| 45 | 28624.540293007158 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_45.log |
| 46 | 28849.51034799451 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_46.log |
| 47 | 28810.6982850004 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_47.log |
| 48 | 28775.787994993152 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_48.log |
| 49 | 28624.530052009504 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_49.log |
| 50 | 28632.14433999383 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_50.log |
| 51 | 28779.522425000323 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_51.log |
| 52 | 28740.936911985045 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_52.log |
| 53 | 28892.668474989478 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_53.log |
| 54 | 28839.373157010414 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_54.log |
| 55 | 28791.99351501302 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_55.log |
| 56 | 28791.194930003257 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_56.log |
| 57 | 28879.736333008623 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_57.log |
| 58 | 28938.0689279933 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_58.log |
| 59 | 28779.611829988426 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_59.log |
| 60 | 28784.52091201325 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_60.log |
| 61 | 28841.679916979047 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_61.log |
| 62 | 28767.827005998697 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_62.log |
| 63 | 28633.278813998913 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_63.log |
| 64 | 28892.07246399019 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/nocache/request_64.log |

## cold_then_warm

- measured total latency ms: `113317.07118704799`
- preload latency ms: `0.0`
- total with preload latency ms: `113317.07118704799`
- mean request latency ms: `1770.5792372976248`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| 1 | 5159.884568012785 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_01.log |
| 2 | 1724.2184169881511 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_02.log |
| 3 | 1743.580212991219 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_03.log |
| 4 | 1769.4262680015527 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_04.log |
| 5 | 1666.607182007283 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_05.log |
| 6 | 1679.5274270116352 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_06.log |
| 7 | 1757.601302000694 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_07.log |
| 8 | 1747.252472996479 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_08.log |
| 9 | 1660.343114985153 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_09.log |
| 10 | 1722.5988159771077 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_10.log |
| 11 | 1699.4671310239937 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_11.log |
| 12 | 1719.5591800264083 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_12.log |
| 13 | 1667.8425449936185 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_13.log |
| 14 | 1740.8866379992105 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_14.log |
| 15 | 1736.691375990631 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_15.log |
| 16 | 1719.8733249970246 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_16.log |
| 17 | 1682.52768801176 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_17.log |
| 18 | 1768.1242059916258 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_18.log |
| 19 | 1741.3669030065648 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_19.log |
| 20 | 1774.993289989652 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_20.log |
| 21 | 1752.8258909878787 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_21.log |
| 22 | 1749.6936949901283 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_22.log |
| 23 | 1736.6891730052885 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_23.log |
| 24 | 1691.6859819903038 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_24.log |
| 25 | 1673.625441006152 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_25.log |
| 26 | 1762.2064249881078 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_26.log |
| 27 | 1690.6318370020017 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_27.log |
| 28 | 1724.3143340165261 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_28.log |
| 29 | 1674.776728003053 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_29.log |
| 30 | 1757.3578369920142 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_30.log |
| 31 | 1708.296603988856 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_31.log |
| 32 | 1743.4825920208823 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_32.log |
| 33 | 1679.7960980038624 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_33.log |
| 34 | 1768.579187017167 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_34.log |
| 35 | 1769.450110004982 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_35.log |
| 36 | 1764.3388680007774 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_36.log |
| 37 | 1687.3616910015699 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_37.log |
| 38 | 1735.6784289877396 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_38.log |
| 39 | 1701.7885709938128 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_39.log |
| 40 | 1675.7127119926736 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_40.log |
| 41 | 1745.671509008389 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_41.log |
| 42 | 1704.051677021198 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_42.log |
| 43 | 1749.0572620008606 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_43.log |
| 44 | 1692.8424850048032 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_44.log |
| 45 | 1683.559735014569 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_45.log |
| 46 | 1690.1669669896364 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_46.log |
| 47 | 1699.8226289870217 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_47.log |
| 48 | 1691.3352580158971 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_48.log |
| 49 | 1726.5324580075685 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_49.log |
| 50 | 1660.370180994505 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_50.log |
| 51 | 1757.0251089928206 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_51.log |
| 52 | 1688.3311510027852 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_52.log |
| 53 | 1678.3558370079845 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_53.log |
| 54 | 1731.1896560131572 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_54.log |
| 55 | 1697.114745998988 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_55.log |
| 56 | 1768.6910039919894 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_56.log |
| 57 | 1707.2326119814534 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_57.log |
| 58 | 1747.8890610218514 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_58.log |
| 59 | 1750.6117209850345 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_59.log |
| 60 | 1690.9242690016981 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_60.log |
| 61 | 1699.4252860022243 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_61.log |
| 62 | 1686.065415997291 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_62.log |
| 63 | 1669.3350500136148 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_63.log |
| 64 | 1670.8058399963193 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/cold_then_warm/request_64.log |

## preloaded_warm

- measured total latency ms: `109382.28264899226`
- preload latency ms: `5190.308530000038`
- total with preload latency ms: `114572.5911789923`
- mean request latency ms: `1709.098166390504`

| run_index | latency_ms | response_text | log_path |
| --- | --- | --- | --- |
| preload | 5190.308530000038 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/preload.log |
| 1 | 1751.2798350071535 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_01.log |
| 2 | 1701.5164640033618 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_02.log |
| 3 | 1667.6174259919208 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_03.log |
| 4 | 1739.997761003906 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_04.log |
| 5 | 1702.1383319806773 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_05.log |
| 6 | 1717.25208798307 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_06.log |
| 7 | 1769.0644960093778 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_07.log |
| 8 | 1681.0385640128516 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_08.log |
| 9 | 1697.0117919845507 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_09.log |
| 10 | 1747.808208980132 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_10.log |
| 11 | 1743.862937000813 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_11.log |
| 12 | 1729.1058980044909 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_12.log |
| 13 | 1693.711206986336 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_13.log |
| 14 | 1665.8294970111456 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_14.log |
| 15 | 1703.6463299882598 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_15.log |
| 16 | 1680.356009019306 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_16.log |
| 17 | 1748.277983017033 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_17.log |
| 18 | 1678.8310479896609 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_18.log |
| 19 | 1652.8698809852358 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_19.log |
| 20 | 1742.911023000488 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_20.log |
| 21 | 1699.0862720122095 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_21.log |
| 22 | 1707.681305008009 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_22.log |
| 23 | 1751.1666200007312 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_23.log |
| 24 | 1731.0079129820224 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_24.log |
| 25 | 1707.7557510056067 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_25.log |
| 26 | 1722.189605992753 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_26.log |
| 27 | 1667.4299860023893 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_27.log |
| 28 | 1692.381322995061 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_28.log |
| 29 | 1704.4178240175825 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_29.log |
| 30 | 1702.7721549966373 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_30.log |
| 31 | 1782.741809001891 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_31.log |
| 32 | 1684.9617669940926 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_32.log |
| 33 | 1710.3543150005862 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_33.log |
| 34 | 1717.2022470040247 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_34.log |
| 35 | 1743.8205540238414 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_35.log |
| 36 | 1670.9488710039295 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_36.log |
| 37 | 1671.0297290119343 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_37.log |
| 38 | 1685.0191999983508 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_38.log |
| 39 | 1752.704457991058 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_39.log |
| 40 | 1693.5872239992023 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_40.log |
| 41 | 1727.6184880174696 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_41.log |
| 42 | 1741.859048983315 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_42.log |
| 43 | 1667.261413007509 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_43.log |
| 44 | 1704.7255809884518 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_44.log |
| 45 | 1694.2236149916425 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_45.log |
| 46 | 1678.1956040067598 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_46.log |
| 47 | 1708.3243660163134 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_47.log |
| 48 | 1752.0056089852005 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_48.log |
| 49 | 1653.1470799818635 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_49.log |
| 50 | 1746.3852769869845 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_50.log |
| 51 | 1689.7621109965257 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_51.log |
| 52 | 1684.8362059972715 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_52.log |
| 53 | 1723.5402259975672 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_53.log |
| 54 | 1686.4645169989672 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_54.log |
| 55 | 1671.9248190056533 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_55.log |
| 56 | 1682.2137430135626 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_56.log |
| 57 | 1748.0071450117975 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_57.log |
| 58 | 1750.6317789957393 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_58.log |
| 59 | 1704.865981999319 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_59.log |
| 60 | 1686.6626840201207 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_60.log |
| 61 | 1754.3465229973663 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_61.log |
| 62 | 1688.7312670005485 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_62.log |
| 63 | 1747.7428569982294 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_63.log |
| 64 | 1676.4209989923984 | OK. | docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/logs/preloaded_warm/request_64.log |

