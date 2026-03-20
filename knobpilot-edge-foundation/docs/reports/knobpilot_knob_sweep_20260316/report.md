# KnobPilot Exhaustive Knob Sweep

- scenarios: `4`
- workloads: `3`
- evaluated rows: `96048`

## Optimization Targets

- `warm_cache_gain` on `vlm_one_shot`: `18.794445`. Warm-cache best latency improves 18.794x versus nominal.
- `warm_cache_gain` on `multimodal_rag`: `4.812437`. Warm-cache best latency improves 4.812x versus nominal.
- `thermal_pressure_penalty` on `voice_assistant`: `1.065109`. Thermal pressure slows best latency by 1.065x versus nominal.
- `queue_backlog_penalty` on `voice_assistant`: `1.05919`. Queue backlog slows best latency by 1.059x versus nominal.
- `warm_cache_gain` on `voice_assistant`: `1.022581`. Warm-cache best latency improves 1.023x versus nominal.
- `thermal_pressure_penalty` on `multimodal_rag`: `1.011384`. Thermal pressure slows best latency by 1.011x versus nominal.
- `queue_backlog_penalty` on `multimodal_rag`: `1.010349`. Queue backlog slows best latency by 1.010x versus nominal.
- `thermal_pressure_penalty` on `vlm_one_shot`: `1.004538`. Thermal pressure slows best latency by 1.005x versus nominal.
- `queue_backlog_penalty` on `vlm_one_shot`: `1.004126`. Queue backlog slows best latency by 1.004x versus nominal.

## Scenario `nominal`

- runtime state: `{"hot_stage_ids": [], "queue_depth": 0, "thermal_headroom": 1.0}`

### vlm_one_shot

- manifest count: `36`
- baseline manifest: `vlm_one_shot__fastvlm.cpu@fastvlm.img512.tokens96.frames1`
- best by latency: `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1` latency=`4847.4896` quality=`0.99`
- best by score: `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1` score=`-157.20648` latency=`4847.4896`
- best by quality: `vlm_one_shot__fastvlm.npu@fastvlm.img768.tokens256.frames1` quality=`0.99`
- latency-quality frontier count: `1`
- best latency speedup vs baseline: `1.0`

Top speedups vs baseline:

- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1` speedup=`1.0` latency_ms=`4847.4896` quality=`0.94`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens128.frames1` speedup=`1.0` latency_ms=`4847.4896` quality=`0.95`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens160.frames1` speedup=`1.0` latency_ms=`4847.4896` quality=`0.96`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens192.frames1` speedup=`1.0` latency_ms=`4847.4896` quality=`0.97`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens224.frames1` speedup=`1.0` latency_ms=`4847.4896` quality=`0.98`

### voice_assistant

- manifest count: `648`
- baseline manifest: `voice_assistant__whisper.cpu@whisper.chunk1.overlap_small__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out128` latency=`675.787` quality=`0.9025`
- best by score: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam4.ctx1024.out32` score=`50.14065` latency=`676.387`
- best by quality: `voice_assistant__whisper.npu@whisper.chunk2.overlap_medium__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.92`
- latency-quality frontier count: `2`
- best latency speedup vs baseline: `1.684593222420674`

Top speedups vs baseline:

- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.684593` latency_ms=`675.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.684593` latency_ms=`675.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out128` speedup=`1.684593` latency_ms=`675.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.684593` latency_ms=`675.787` quality=`0.8556`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.684593` latency_ms=`675.787` quality=`0.865`

### multimodal_rag

- manifest count: `23328`
- baseline manifest: `multimodal_rag__fastvlm.cpu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk8.rerank4.chunk256__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out128` latency=`5797.604` quality=`0.9025`
- best by score: `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out64` score=`-212.7902` latency=`5798.204`
- best by quality: `multimodal_rag__fastvlm.npu@fastvlm.img768.tokens256.frames1__embeddinggemma.gpu@embedding.topk16.rerank8.chunk256__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.9363`
- latency-quality frontier count: `3`
- best latency speedup vs baseline: `1.0797983270330294`

Top speedups vs baseline:

- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.079798` latency_ms=`5797.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.079798` latency_ms=`5797.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out128` speedup=`1.079798` latency_ms=`5797.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.079798` latency_ms=`5797.604` quality=`0.8269`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.079798` latency_ms=`5797.604` quality=`0.8269`


## Scenario `warm_cache`

- runtime state: `{"hot_stage_ids": ["fastvlm.npu", "gemma270.npu", "embeddinggemma.gpu"], "queue_depth": 0, "thermal_headroom": 1.0}`

### vlm_one_shot

- manifest count: `36`
- baseline manifest: `vlm_one_shot__fastvlm.cpu@fastvlm.img512.tokens96.frames1`
- best by latency: `vlm_one_shot__fastvlm.npu@fastvlm.img512.tokens96.frames1` latency=`257.9214` quality=`0.9567`
- best by score: `vlm_one_shot__fastvlm.npu@fastvlm.img512.tokens96.frames1` score=`70.14193` latency=`257.9214`
- best by quality: `vlm_one_shot__fastvlm.cpu@fastvlm.img768.tokens256.frames1` quality=`0.99`
- latency-quality frontier count: `2`
- best latency speedup vs baseline: `18.79444512940764`

Top speedups vs baseline:

- `vlm_one_shot__fastvlm.npu@fastvlm.img512.tokens96.frames1` speedup=`18.794445` latency_ms=`257.9214` quality=`0.9567`
- `vlm_one_shot__fastvlm.npu@fastvlm.img384.tokens96.frames1` speedup=`16.680217` latency_ms=`290.6131` quality=`0.94`
- `vlm_one_shot__fastvlm.npu@fastvlm.img384.tokens128.frames1` speedup=`13.607546` latency_ms=`356.2354` quality=`0.95`
- `vlm_one_shot__fastvlm.npu@fastvlm.img768.tokens96.frames1` speedup=`12.61187` latency_ms=`384.3593` quality=`0.99`
- `vlm_one_shot__fastvlm.npu@fastvlm.img384.tokens160.frames1` speedup=`11.490814` latency_ms=`421.8578` quality=`0.96`

### voice_assistant

- manifest count: `648`
- baseline manifest: `voice_assistant__whisper.cpu@whisper.chunk1.overlap_small__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_small__gemma270.npu@gemma.greedy.ctx1024.out128` latency=`660.864` quality=`0.9025`
- best by score: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma270.npu@gemma.beam4.ctx1024.out32` score=`50.8868` latency=`661.464`
- best by quality: `voice_assistant__whisper.npu@whisper.chunk2.overlap_medium__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.92`
- latency-quality frontier count: `2`
- best latency speedup vs baseline: `1.7226330984892506`

Top speedups vs baseline:

- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma270.npu@gemma.greedy.ctx1024.out32` speedup=`1.722633` latency_ms=`660.864` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma270.npu@gemma.greedy.ctx1024.out64` speedup=`1.722633` latency_ms=`660.864` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma270.npu@gemma.greedy.ctx1024.out128` speedup=`1.722633` latency_ms=`660.864` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma270.npu@gemma.greedy.ctx1024.out32` speedup=`1.722633` latency_ms=`660.864` quality=`0.8556`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma270.npu@gemma.greedy.ctx1024.out64` speedup=`1.722633` latency_ms=`660.864` quality=`0.865`

### multimodal_rag

- manifest count: `23328`
- baseline manifest: `multimodal_rag__fastvlm.cpu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk8.rerank4.chunk256__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank8.chunk256__gemma270.npu@gemma.greedy.ctx1024.out32` latency=`1204.7127` quality=`0.8425`
- best by score: `multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma270.npu@gemma.beam4.ctx1024.out64` score=`16.394365` latency=`1206.5127`
- best by quality: `multimodal_rag__fastvlm.cpu@fastvlm.img768.tokens96.frames1__embeddinggemma.gpu@embedding.topk16.rerank8.chunk256__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.9363`
- latency-quality frontier count: `5`
- best latency speedup vs baseline: `5.196461446783121`

Top speedups vs baseline:

- `multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma270.npu@gemma.greedy.ctx1024.out32` speedup=`5.196461` latency_ms=`1204.7127` quality=`0.8113`
- `multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma270.npu@gemma.greedy.ctx1024.out64` speedup=`5.196461` latency_ms=`1204.7127` quality=`0.8113`
- `multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma270.npu@gemma.greedy.ctx1024.out128` speedup=`5.196461` latency_ms=`1204.7127` quality=`0.8113`
- `multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma270.npu@gemma.greedy.ctx1024.out32` speedup=`5.196461` latency_ms=`1204.7127` quality=`0.8269`
- `multimodal_rag__fastvlm.npu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma270.npu@gemma.greedy.ctx1024.out64` speedup=`5.196461` latency_ms=`1204.7127` quality=`0.8269`


## Scenario `thermal_pressure`

- runtime state: `{"hot_stage_ids": [], "queue_depth": 1, "thermal_headroom": 0.45}`

### vlm_one_shot

- manifest count: `36`
- baseline manifest: `vlm_one_shot__fastvlm.cpu@fastvlm.img512.tokens96.frames1`
- best by latency: `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1` latency=`4869.4896` quality=`0.99`
- best by score: `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1` score=`-160.50648` latency=`4869.4896`
- best by quality: `vlm_one_shot__fastvlm.npu@fastvlm.img768.tokens256.frames1` quality=`0.99`
- latency-quality frontier count: `1`
- best latency speedup vs baseline: `1.0`

Top speedups vs baseline:

- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1` speedup=`1.0` latency_ms=`4869.4896` quality=`0.94`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens128.frames1` speedup=`1.0` latency_ms=`4869.4896` quality=`0.95`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens160.frames1` speedup=`1.0` latency_ms=`4869.4896` quality=`0.96`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens192.frames1` speedup=`1.0` latency_ms=`4869.4896` quality=`0.97`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens224.frames1` speedup=`1.0` latency_ms=`4869.4896` quality=`0.98`

### voice_assistant

- manifest count: `648`
- baseline manifest: `voice_assistant__whisper.cpu@whisper.chunk1.overlap_small__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out128` latency=`719.787` quality=`0.9025`
- best by score: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam4.ctx1024.out32` score=`45.74065` latency=`720.387`
- best by quality: `voice_assistant__whisper.npu@whisper.chunk2.overlap_medium__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.92`
- latency-quality frontier count: `2`
- best latency speedup vs baseline: `1.642744589718903`

Top speedups vs baseline:

- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.642745` latency_ms=`719.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.642745` latency_ms=`719.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out128` speedup=`1.642745` latency_ms=`719.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.642745` latency_ms=`719.787` quality=`0.8556`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.642745` latency_ms=`719.787` quality=`0.865`

### multimodal_rag

- manifest count: `23328`
- baseline manifest: `multimodal_rag__fastvlm.cpu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk8.rerank4.chunk256__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out128` latency=`5863.604` quality=`0.9025`
- best by score: `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out64` score=`-218.2902` latency=`5864.204`
- best by quality: `multimodal_rag__fastvlm.npu@fastvlm.img768.tokens256.frames1__embeddinggemma.gpu@embedding.topk16.rerank8.chunk256__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.9363`
- latency-quality frontier count: `3`
- best latency speedup vs baseline: `1.0789001269526386`

Top speedups vs baseline:

- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.0789` latency_ms=`5863.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.0789` latency_ms=`5863.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out128` speedup=`1.0789` latency_ms=`5863.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.0789` latency_ms=`5863.604` quality=`0.8269`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.0789` latency_ms=`5863.604` quality=`0.8269`


## Scenario `queue_backlog`

- runtime state: `{"hot_stage_ids": [], "queue_depth": 3, "thermal_headroom": 0.75}`

### vlm_one_shot

- manifest count: `36`
- baseline manifest: `vlm_one_shot__fastvlm.cpu@fastvlm.img512.tokens96.frames1`
- best by latency: `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1` latency=`4867.4896` quality=`0.99`
- best by score: `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens256.frames1` score=`-159.20648` latency=`4867.4896`
- best by quality: `vlm_one_shot__fastvlm.npu@fastvlm.img768.tokens256.frames1` quality=`0.99`
- latency-quality frontier count: `1`
- best latency speedup vs baseline: `1.0`

Top speedups vs baseline:

- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens96.frames1` speedup=`1.0` latency_ms=`4867.4896` quality=`0.94`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens128.frames1` speedup=`1.0` latency_ms=`4867.4896` quality=`0.95`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens160.frames1` speedup=`1.0` latency_ms=`4867.4896` quality=`0.96`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens192.frames1` speedup=`1.0` latency_ms=`4867.4896` quality=`0.97`
- `vlm_one_shot__fastvlm.cpu@fastvlm.img384.tokens224.frames1` speedup=`1.0` latency_ms=`4867.4896` quality=`0.98`

### voice_assistant

- manifest count: `648`
- baseline manifest: `voice_assistant__whisper.cpu@whisper.chunk1.overlap_small__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out128` latency=`715.787` quality=`0.9025`
- best by score: `voice_assistant__whisper.cpu@whisper.chunk2.overlap_medium__gemma1b.npu@gemma.beam4.ctx1024.out32` score=`47.14065` latency=`716.387`
- best by quality: `voice_assistant__whisper.npu@whisper.chunk2.overlap_medium__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.92`
- latency-quality frontier count: `2`
- best latency speedup vs baseline: `1.646336410133182`

Top speedups vs baseline:

- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.646336` latency_ms=`715.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.646336` latency_ms=`715.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_none__gemma1b.npu@gemma.greedy.ctx1024.out128` speedup=`1.646336` latency_ms=`715.787` quality=`0.855`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.646336` latency_ms=`715.787` quality=`0.8556`
- `voice_assistant__whisper.cpu@whisper.chunk0p5.overlap_small__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.646336` latency_ms=`715.787` quality=`0.865`

### multimodal_rag

- manifest count: `23328`
- baseline manifest: `multimodal_rag__fastvlm.cpu@fastvlm.img512.tokens96.frames1__embeddinggemma.cpu@embedding.topk8.rerank4.chunk256__gemma270.cpu@gemma.greedy.ctx1024.out32`
- best by latency: `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out128` latency=`5857.604` quality=`0.9025`
- best by score: `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk16.rerank8.chunk256__gemma1b.npu@gemma.beam4.ctx1024.out64` score=`-216.7902` latency=`5858.204`
- best by quality: `multimodal_rag__fastvlm.npu@fastvlm.img768.tokens256.frames1__embeddinggemma.gpu@embedding.topk16.rerank8.chunk256__gemma1b.cpu@gemma.beam4.ctx1024.out128` quality=`0.9363`
- latency-quality frontier count: `3`
- best latency speedup vs baseline: `1.07898094510998`

Top speedups vs baseline:

- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.078981` latency_ms=`5857.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.078981` latency_ms=`5857.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank0.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out128` speedup=`1.078981` latency_ms=`5857.604` quality=`0.8113`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out32` speedup=`1.078981` latency_ms=`5857.604` quality=`0.8269`
- `multimodal_rag__fastvlm.cpu@fastvlm.img384.tokens96.frames1__embeddinggemma.cpu@embedding.topk4.rerank4.chunk256__gemma1b.npu@gemma.greedy.ctx1024.out64` speedup=`1.078981` latency_ms=`5857.604` quality=`0.8269`

