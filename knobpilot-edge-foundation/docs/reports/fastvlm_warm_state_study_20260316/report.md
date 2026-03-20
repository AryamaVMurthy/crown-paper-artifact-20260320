# FastVLM Warm-State Study

- status: `pass`
- manifest count: `2`
- run count: `6`
- best cold manifest: `vlm-one-shot-cpu-small`
- best warm manifest: `vlm-one-shot-cpu-small`

## Manifest Summary

| manifest_id | backend | cold_total_ms | warm_total_ms | cold_primary_ms | warm_primary_ms | warm_total_speedup | warm_primary_speedup |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| vlm-one-shot-cpu-small | cpu | 4819.388359988807 | 5004.642251005862 | 4819.388359988807 | 5004.642251005862 | 0.962984 | 0.962984 |
| vlm-one-shot-npu-small | npu | 5671.631943012471 | 5661.060233498574 | 5671.631943012471 | 5661.060233498574 | 1.001867 | 1.001867 |

## Runs

- `vlm-one-shot-cpu-small` run_kind=`cold` run_index=`0` status=`pass` total_ms=`4819.388359988807` primary_ms=`4819.388359988807` validation_ms=`104.82`
- `vlm-one-shot-cpu-small` run_kind=`warm` run_index=`1` status=`pass` total_ms=`4971.008945998619` primary_ms=`4971.008945998619` validation_ms=`101.57900000000001`
- `vlm-one-shot-cpu-small` run_kind=`warm` run_index=`2` status=`pass` total_ms=`5038.2755560131045` primary_ms=`5038.2755560131045` validation_ms=`102.03899999999999`
- `vlm-one-shot-npu-small` run_kind=`cold` run_index=`0` status=`pass` total_ms=`5671.631943012471` primary_ms=`5671.631943012471` validation_ms=`103.869`
- `vlm-one-shot-npu-small` run_kind=`warm` run_index=`1` status=`pass` total_ms=`5665.634504999616` primary_ms=`5665.634504999616` validation_ms=`107.66`
- `vlm-one-shot-npu-small` run_kind=`warm` run_index=`2` status=`pass` total_ms=`5656.485961997532` primary_ms=`5656.485961997532` validation_ms=`107.566`
