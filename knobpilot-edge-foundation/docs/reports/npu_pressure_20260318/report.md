# NPU Pressure Report

- bounded claim: This is bounded NPU-pressure avoidance evidence, not a standalone concurrent accelerator contention microbenchmark.

| signal_id | winner_manifest_id | winner_backend_pattern | value | interpretation |
| --- | --- | --- | --- | --- |
| baseline_winner | multimodal-rag-mixed-cpu | npu->cpu->npu | 6506.124271004319 | retained live baseline winner prefers CPU retrieval helper over the more accelerator-heavy GPU retrieval lane |
| gpu_vs_cpu_retrieval_speedup | multimodal-rag-mixed-cpu | npu->cpu->npu | 1.2490644701911413 | measured bundle shows mixed CPU retrieval beating mixed GPU retrieval by a meaningful margin |
| mixed_stream_stability | multimodal-rag-mixed-cpu | npu->cpu->npu | 25.61973000609214 | the same mixed CPU retrieval path stays stable under repeated mixed-stream pressure |

