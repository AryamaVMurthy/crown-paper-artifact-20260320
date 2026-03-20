# LiteRT Adreno GPU Design

Goal: qualify LiteRT-LM GPU execution on the connected SM8750P device by making backend selection explicit and then validating Adreno paths end to end for Gemma and FastVLM.

Current evidence:
- The device GPU is `Adreno 830`.
- The current LiteRT-LM runner always lands on `LITERT_CL` for GPU.
- On-device GPU runs fully delegate to OpenCL and then fail during decode:
  - Gemma: decode logits become `nan`.
  - FastVLM: decode logits become `nan`.
- Existing OpenCL-side flags already tried in this workspace do not recover correctness:
  - `force_f32`
  - `conv_type=float`
  - `convert_weights_on_gpu=false`
  - `share_constant_tensors=false`
  - `sampler_backend=cpu`
  - `sampler_handles_input=false`
- Upstream LiteRT exposes explicit GPU backend selection (`automatic`, `OpenCL`, `OpenGL`, `WebGPU`), but LiteRT-LM does not expose that choice in `litert_lm_advanced_main`.

Recommended approach:
1. Add an explicit LiteRT-LM flag and settings field for GPU backend selection.
2. Plumb that setting into the LiteRT GPU compilation options without adding any hidden fallback logic.
3. Rebuild the Android runner and test explicit Adreno alternatives in order:
   - `opengl` with `gpu_external_tensor_mode=true`
   - `webgpu` if OpenGL does not recover correctness
4. Keep sampler selection explicit during qualification:
   - for non-OpenCL GPU backends, use `sampler_backend=cpu` and `sampler_handles_input=false`
5. Only after a backend is numerically sane, run full benchmarks and update the organized matrix.

Why this design:
- It is the smallest source change that tests the strongest remaining hypothesis: the failure is in the OpenCL backend rather than in the generic GPU path.
- It avoids hidden fallback behavior.
- It creates a reusable, user-visible control for future profiling on Adreno.
