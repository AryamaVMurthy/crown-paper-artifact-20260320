# Voice Assistant Warm-State Study

- status: `pass`
- manifest count: `3`
- run count: `9`
- best cold manifest: `voice-assistant-hybrid-small`
- best warm manifest: `voice-assistant-hybrid-small`

## Manifest Summary

| manifest_id | cold_total_ms | warm_total_ms | cold_primary_ms | warm_primary_ms | warm_total_speedup | warm_primary_speedup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| voice-assistant-cpu-small | 1512.9113130050246 | 1486.2634494948434 | 1512.9113130050246 | 1486.2634494948434 | 1.017929 | 1.017929 |
| voice-assistant-hybrid-small | 661.064 | 666.9214999999999 | 661.064 | 666.9214999999999 | 0.991217 | 0.991217 |
| voice-assistant-npu-small | 4768.985 | 4770.24 | 4768.985 | 4770.24 | 0.999737 | 0.999737 |

## Runs

- `voice-assistant-cpu-small` run_kind=`cold` run_index=`0` status=`pass` total_ms=`1512.9113130050246` primary_ms=`1512.9113130050246` validation_ms=`751.4362759975484`
- `voice-assistant-cpu-small` run_kind=`warm` run_index=`1` status=`pass` total_ms=`1493.0340130027616` primary_ms=`1493.0340130027616` validation_ms=`717.0072890003212`
- `voice-assistant-cpu-small` run_kind=`warm` run_index=`2` status=`pass` total_ms=`1479.492885986925` primary_ms=`1479.492885986925` validation_ms=`734.1392629896291`
- `voice-assistant-hybrid-small` run_kind=`cold` run_index=`0` status=`pass` total_ms=`661.064` primary_ms=`661.064` validation_ms=`54.398`
- `voice-assistant-hybrid-small` run_kind=`warm` run_index=`1` status=`pass` total_ms=`656.962` primary_ms=`656.962` validation_ms=`55.899`
- `voice-assistant-hybrid-small` run_kind=`warm` run_index=`2` status=`pass` total_ms=`676.881` primary_ms=`676.881` validation_ms=`55.474`
- `voice-assistant-npu-small` run_kind=`cold` run_index=`0` status=`pass` total_ms=`4768.985` primary_ms=`4768.985` validation_ms=`52.651`
- `voice-assistant-npu-small` run_kind=`warm` run_index=`1` status=`pass` total_ms=`4769.999` primary_ms=`4769.999` validation_ms=`52.921`
- `voice-assistant-npu-small` run_kind=`warm` run_index=`2` status=`pass` total_ms=`4770.481` primary_ms=`4770.481` validation_ms=`54.705`
