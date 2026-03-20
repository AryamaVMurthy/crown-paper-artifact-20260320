# 2026-03-18 Repeated Service-Window Ranking

Fresh live repeated-window runs on March 18, 2026:

| stage_id | request_count | control | selected policy | speedup vs nocache | speedup vs alternative after preload cost | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `gemma1b.cpu` | `8` | repeated same-model service | `cold_then_warm` | `8.996351x` | `1.123017x` | keep |
| `gemma1b.cpu` | `16` | repeated same-model service | `cold_then_warm` | `9.611909x` | `1.056058x` | keep |
| `gemma1b.cpu` | `32` | repeated same-model service | `cold_then_warm` | `9.903430x` | `1.028906x` | keep |
| `gemma270.cpu` | `8` | repeated same-model service | `cold_then_warm` | `1.864401x` | `1.101788x` | keep as secondary |
| `gemma270.cpu` | `16` | repeated same-model service | `cold_then_warm` | `1.916265x` | `1.102651x` | keep as secondary |
| `fastvlm.cpu` | `4` | repeated image VLM service | `cold_then_warm` | `1.277325x` | `1.003435x` | secondary only |
| `fastvlm.cpu` | `8` | repeated image VLM service | `cold_then_warm` | `1.437808x` | `1.123018x` | secondary only |

Source reports:
- [gemma1b_resident_window_scheduler_req8_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_resident_window_scheduler_req8_20260318/report.md)
- [hierarchical_cache_scheduler_gemma_req16_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/hierarchical_cache_scheduler_gemma_req16_20260318/report.md)
- [hierarchical_cache_scheduler_gemma_req32_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/hierarchical_cache_scheduler_gemma_req32_20260318/report.md)
- [gemma270_cpu_cache_resident_service_req8_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma270_cpu_cache_resident_service_req8_20260318/report.md)
- [gemma270_cpu_cache_resident_service_req16_t8_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma270_cpu_cache_resident_service_req16_t8_20260318/report.md)
- [fastvlm_cpu_cache_resident_service_req4_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/fastvlm_cpu_cache_resident_service_req4_20260318/report.md)
- [fastvlm_cpu_cache_resident_service_req8_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/fastvlm_cpu_cache_resident_service_req8_20260318/report.md)

Interpretation:
- `gemma1b.cpu` remains the only heavy cache-aware service-window win.
- `gemma270.cpu` has a real repeated-window gain that improves with a larger service window and prefers `8` threads over `1`, but it is still not in the same class as `gemma1b.cpu`.
- `fastvlm.cpu` benefits from warm reuse in repeated service mode and improves with a larger service window, but the gain is still too small to drive the main scheduler story.
- For all three repeated-window runs, `cold_then_warm` beats `preloaded_warm` once preload cost is included.

Scheduler implication:
- promote repeated-window routing for `gemma1b.cpu`
- keep `gemma270.cpu` as a secondary cache-aware service result
- keep `fastvlm.cpu` as a low-priority secondary repeated-window result
