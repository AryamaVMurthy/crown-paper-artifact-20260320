# NPU-First Pipeline Variants

- baseline variant: `rag-default`
- best variant: `rag-htp-burst`
- best speedup vs baseline: `1.062246`
- pass rows: `4/4`

| variant_id | status | latency_ms | semantic_pass | logs_dir |
| --- | --- | --- | --- | --- |
| rag-default | pass | 6787.20728001078 | True | docs/reports/rag_npu_first_variants_20260318/logs/rag-default |
| rag-vtcm-8mb | pass | 6527.815966983446 | True | docs/reports/rag_npu_first_variants_20260318/logs/rag-vtcm-8mb |
| rag-htp-burst | pass | 6389.489298997959 | True | docs/reports/rag_npu_first_variants_20260318/logs/rag-htp-burst |
| rag-htp-burst-vtcm-8mb | pass | 6430.971315995676 | True | docs/reports/rag_npu_first_variants_20260318/logs/rag-htp-burst-vtcm-8mb |
