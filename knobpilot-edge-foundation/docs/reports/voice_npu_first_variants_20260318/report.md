# NPU-First Pipeline Variants

- baseline variant: `voice-default`
- best variant: `voice-htp-burst-vtcm-8mb`
- best speedup vs baseline: `1.036522`
- pass rows: `4/4`

| variant_id | status | latency_ms | semantic_pass | logs_dir |
| --- | --- | --- | --- | --- |
| voice-default | pass | 664.362 | True | docs/reports/voice_npu_first_variants_20260318/logs/voice-default |
| voice-vtcm-8mb | pass | 662.206 | True | docs/reports/voice_npu_first_variants_20260318/logs/voice-vtcm-8mb |
| voice-htp-burst | pass | 661.343 | True | docs/reports/voice_npu_first_variants_20260318/logs/voice-htp-burst |
| voice-htp-burst-vtcm-8mb | pass | 640.953 | True | docs/reports/voice_npu_first_variants_20260318/logs/voice-htp-burst-vtcm-8mb |
