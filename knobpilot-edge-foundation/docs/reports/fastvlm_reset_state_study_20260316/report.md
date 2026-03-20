# FastVLM Reset-State Study

- status: `pass`
- manifest count: `2`
- run count: `10`
- repeat count: `5`
- reset stage ids: `['fastvlm.cpu', 'fastvlm.npu']`
- best reset manifest: `vlm-one-shot-npu-small`

## Manifest Summary

| manifest_id | backend | pass_count | fail_count | crash_count | mean_total_ms | mean_primary_ms | mean_validation_ms | all_semantic_pass |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| vlm-one-shot-cpu-small | cpu | 5 | 0 | 0 | 5640.6114792014705 | 5640.6114792014705 | 102.9588 | True |
| vlm-one-shot-npu-small | npu | 5 | 0 | 0 | 5637.013664803817 | 5637.013664803817 | 103.76200000000001 | True |

## Runs

- `vlm-one-shot-cpu-small` run_index=`0` status=`pass` total_ms=`5557.665820000693` primary_ms=`5557.665820000693` validation_ms=`102.60300000000001` error=`None`
- `vlm-one-shot-npu-small` run_index=`0` status=`pass` total_ms=`5623.872611002298` primary_ms=`5623.872611002298` validation_ms=`102.22800000000001` error=`None`
- `vlm-one-shot-cpu-small` run_index=`1` status=`pass` total_ms=`5570.538870000746` primary_ms=`5570.538870000746` validation_ms=`104.09700000000001` error=`None`
- `vlm-one-shot-npu-small` run_index=`1` status=`pass` total_ms=`5643.360553003731` primary_ms=`5643.360553003731` validation_ms=`104.89699999999999` error=`None`
- `vlm-one-shot-cpu-small` run_index=`2` status=`pass` total_ms=`5664.4882450054865` primary_ms=`5664.4882450054865` validation_ms=`107.80600000000001` error=`None`
- `vlm-one-shot-npu-small` run_index=`2` status=`pass` total_ms=`5598.647642007563` primary_ms=`5598.647642007563` validation_ms=`101.14500000000001` error=`None`
- `vlm-one-shot-cpu-small` run_index=`3` status=`pass` total_ms=`5728.149784001289` primary_ms=`5728.149784001289` validation_ms=`101.467` error=`None`
- `vlm-one-shot-npu-small` run_index=`3` status=`pass` total_ms=`5671.264096003142` primary_ms=`5671.264096003142` validation_ms=`105.524` error=`None`
- `vlm-one-shot-cpu-small` run_index=`4` status=`pass` total_ms=`5682.214676999138` primary_ms=`5682.214676999138` validation_ms=`98.821` error=`None`
- `vlm-one-shot-npu-small` run_index=`4` status=`pass` total_ms=`5647.92342200235` primary_ms=`5647.92342200235` validation_ms=`105.016` error=`None`
