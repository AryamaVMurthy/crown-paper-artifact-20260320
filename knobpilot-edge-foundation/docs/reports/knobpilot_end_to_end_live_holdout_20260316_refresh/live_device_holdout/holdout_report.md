# KnobPilot Live Device Holdout Report

- status: `pass`
- repeat count: `2`
- pass count: `2`
- fail count: `0`
- device serials: `['b360f38e']`

## Runs

- `run_001`: `pass` device=`b360f38e`
- `run_002`: `pass` device=`b360f38e`

## Workloads

### multimodal_rag

- pass count: `2` / `2`
- all pass: `True`
- stable output: `True`
- semantic pass count: `2` / `2`
- all semantic pass: `True`
- latency mean ms: `6369.888908495793`
- latency min ms: `6359.746423999038`
- latency max ms: `6380.031392992548`

### vlm_one_shot

- pass count: `2` / `2`
- all pass: `True`
- stable output: `True`
- semantic pass count: `2` / `2`
- all semantic pass: `True`
- latency mean ms: `5187.448376498651`
- latency min ms: `5141.155417994014`
- latency max ms: `5233.7413350032875`

### voice_assistant

- pass count: `2` / `2`
- all pass: `True`
- stable output: `True`
- semantic pass count: `2` / `2`
- all semantic pass: `True`
- latency mean ms: `670.818`
- latency min ms: `662.538`
- latency max ms: `679.098`

## Stage Probes

- `embeddinggemma.cpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`639.5220830000001`
- `embeddinggemma.gpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`2379.580234`
- `fastvlm.npu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`5656.634999002563`
- `gemma270.cpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`742.392956999538`
- `gemma270.npu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`53.5185`
- `whisper.cpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`605.5`
- `whisper.npu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`4717.0`

## Quality Suite

- status: `pass`
- case count: `9`
- pass count: `18`
- fail count: `0`

- `multimodal_rag.caption_mentions_dog`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `multimodal_rag.caption_mentions_man`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `multimodal_rag.vision_encoder_hardware`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `vlm_one_shot.caption_mentions_dog`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `vlm_one_shot.caption_mentions_man`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `vlm_one_shot.caption_mentions_suit`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `vlm_one_shot.caption_shirt_color`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `voice_assistant.contains_begin`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `voice_assistant.statement_ends_with_fella`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`

## GQA Slice

- status: `pass`
- case count: `5`
- pass count: `10`
- fail count: `0`

- `gqa.001017606`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `gqa.07429187`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `gqa.10579961`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `gqa.11734253`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`
- `gqa.16648936`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`

## GQA Study

- status: `pass`
- case count: `20`
- minimum accuracy: `0.55`
- accuracy mean: `0.6`
- accuracy min: `0.6`
- accuracy max: `0.6`

- run `run_001`: status=`pass` accuracy=`0.6` correct_count=`12`
- run `run_002`: status=`pass` accuracy=`0.6` correct_count=`12`

- `gqa_study.001017606`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.00581491`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.00803712`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.01109414`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.02112498`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.02497729`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.02813110`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.03993870`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.06460482`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.07429187`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.07877676`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.10579961`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.11734253`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.12278875`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.12603227`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.13326990`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.14146980`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.14195512`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.16648936`: correct_count=`2` / `2`, stable_output=`True`, stable_correctness=`True`
- `gqa_study.18396952`: correct_count=`0` / `2`, stable_output=`True`, stable_correctness=`True`
