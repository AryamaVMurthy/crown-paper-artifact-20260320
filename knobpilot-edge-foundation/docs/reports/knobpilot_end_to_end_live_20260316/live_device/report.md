# KnobPilot Live Device Report

- status: `pass`
- device serial: `b360f38e`

## Workloads

### vlm_one_shot

- manifest: `vlm-one-shot-cpu-small`
- status: `pass`
- total latency ms: `5114.915156998904`
- output: `A man with short brown hair, dressed in a blue shirt and a dark suit`

### voice_assistant

- manifest: `voice-assistant-hybrid-small`
- status: `pass`
- total latency ms: `662.2860000000001`
- output: `Yes`

### multimodal_rag

- manifest: `multimodal-rag-mixed-cpu`
- status: `pass`
- total latency ms: `6382.930544998834`
- output: `NPU`

## Quality Suite

- status: `pass`
- case count: `9`
- pass count: `9`
- fail count: `0`

- `vlm_one_shot.caption_mentions_man`: `pass` expected=`yes` observed=`yes`
- `vlm_one_shot.caption_mentions_dog`: `pass` expected=`no` observed=`no`
- `voice_assistant.statement_ends_with_fella`: `pass` expected=`yes` observed=`yes`
- `voice_assistant.contains_begin`: `pass` expected=`no` observed=`no`
- `multimodal_rag.caption_mentions_man`: `pass` expected=`yes` observed=`yes`
- `multimodal_rag.caption_mentions_dog`: `pass` expected=`no` observed=`no`
- `multimodal_rag.vision_encoder_hardware`: `pass` expected=`npu` observed=`npu`
- `vlm_one_shot.caption_mentions_suit`: `pass` expected=`yes` observed=`yes`
- `vlm_one_shot.caption_shirt_color`: `pass` expected=`blue` observed=`blue`

## GQA Slice

- status: `pass`
- case count: `5`
- pass count: `5`
- fail count: `0`

- `gqa.07429187`: `pass` expected=`no` observed=`no`
- `gqa.10579961`: `pass` expected=`yes` observed=`yes`
- `gqa.001017606`: `pass` expected=`bottom` observed=`bottom`
- `gqa.11734253`: `pass` expected=`suit` observed=`suit`
- `gqa.16648936`: `pass` expected=`surfer` observed=`surfer`

## GQA Study

- status: `pass`
- case count: `20`
- correct count: `12`
- incorrect count: `8`
- accuracy: `0.6`
- minimum accuracy: `0.55`
- matcher: `lfm2vl_bench.eval_gqa.is_correct_gqa_answer`

- `gqa_study.02112498`: correct=`False` expected=`no` observed=`yes`
- `gqa_study.14146980`: correct=`False` expected=`van` observed=`car`
- `gqa_study.02497729`: correct=`False` expected=`lady` observed=`Surfer`
- `gqa_study.07429187`: correct=`True` expected=`no` observed=`no`
- `gqa_study.10579961`: correct=`True` expected=`yes` observed=`yes`
- `gqa_study.06460482`: correct=`True` expected=`yes` observed=`yes`
- `gqa_study.03993870`: correct=`False` expected=`left` observed=`right`
- `gqa_study.16648936`: correct=`True` expected=`surfer` observed=`surfer`
- `gqa_study.00803712`: correct=`False` expected=`truck` observed=`Ford Ranger`
- `gqa_study.02813110`: correct=`True` expected=`carriage` observed=`Horse and carriage`
- `gqa_study.13326990`: correct=`False` expected=`brown` observed=`Blue`
- `gqa_study.001017606`: correct=`True` expected=`bottom` observed=`bottom`
- `gqa_study.11734253`: correct=`True` expected=`suit` observed=`suit`
- `gqa_study.14195512`: correct=`True` expected=`no` observed=`no`
- `gqa_study.00581491`: correct=`False` expected=`right` observed=`Left`
- `gqa_study.07877676`: correct=`True` expected=`no` observed=`no`
- `gqa_study.18396952`: correct=`False` expected=`bottom` observed=`top`
- `gqa_study.12278875`: correct=`True` expected=`no` observed=`no`
- `gqa_study.01109414`: correct=`True` expected=`no` observed=`no`
- `gqa_study.12603227`: correct=`True` expected=`green` observed=`green`

## Stage Probes

- `whisper.cpu`: `pass` latency_ms=`610.0`
- `whisper.npu`: `pass` latency_ms=`4711.0`
- `fastvlm.npu`: `pass` latency_ms=`5667.911597993225`
- `gemma270.cpu`: `pass` latency_ms=`726.3900649995776`
- `gemma270.npu`: `pass` latency_ms=`53.16`
- `embeddinggemma.cpu`: `pass` latency_ms=`639.417239`
- `embeddinggemma.gpu`: `pass` latency_ms=`2403.483645`
