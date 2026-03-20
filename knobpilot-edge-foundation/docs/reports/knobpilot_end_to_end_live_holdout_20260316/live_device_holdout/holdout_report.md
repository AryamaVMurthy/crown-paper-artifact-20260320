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
- latency mean ms: `6489.035938494477`
- latency min ms: `6485.5342709961`
- latency max ms: `6492.537605992853`

### vlm_one_shot

- pass count: `2` / `2`
- all pass: `True`
- stable output: `True`
- semantic pass count: `2` / `2`
- all semantic pass: `True`
- latency mean ms: `5786.120881494477`
- latency min ms: `5785.288751992854`
- latency max ms: `5786.9530109961`

### voice_assistant

- pass count: `2` / `2`
- all pass: `True`
- stable output: `True`
- semantic pass count: `2` / `2`
- all semantic pass: `True`
- latency mean ms: `441.24350000000004`
- latency min ms: `431.492`
- latency max ms: `450.995`

## Stage Probes

- `embeddinggemma.cpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`639.122057`
- `embeddinggemma.gpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`2402.625285`
- `fastvlm.npu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`5680.6378814944765`
- `gemma270.cpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`762.40385100391`
- `gemma270.npu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`52.663`
- `whisper.cpu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`338.0`
- `whisper.npu`: pass_count=`2` / `2`, all_pass=`True`, stable_output=`True`, mean_latency_ms=`332.0`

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
