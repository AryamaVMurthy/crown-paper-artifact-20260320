# 2026-03-18 Resident-Window Controller

Implemented controller:
- [resident_window_controller.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scheduler/resident_window_controller.py)
- test: [test_resident_window_controller.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/tests/test_resident_window_controller.py)

Controller input:
- measured service surface:
  - [surface.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_service_optimization_surface_20260317/surface.json)

Controller behavior:
- no hardcoded speedup constants
- selects the nearest measured `(request_count, num_cpu_threads)` row
- recommends the lower-latency policy between:
  - `cold_then_warm`
  - `preloaded_warm`

Observed recommendations on the checked-in measured surface:

| request_count | num_cpu_threads | recommended_policy | recommended_speedup_vs_nocache | source_report_path |
| --- | --- | --- | --- | --- |
| 4 | `None` | `cold_then_warm` | `10.996653` | `docs/reports/gemma1b_cpu_cache_resident_service_20260317/report.json` |
| 8 | `8` | `cold_then_warm` | `13.584560` | `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req8_20260317/report.json` |
| 16 | `8` | `cold_then_warm` | `14.977180` | `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req16_20260317/report.json` |
| 32 | `8` | `cold_then_warm` | `15.859580` | `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req32_20260317/report.json` |
| 64 | `8` | `cold_then_warm` | `16.227839` | `docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/report.json` |

Current interpretation:
- the strongest measured cache-aware scheduler/controller path is a repeated `gemma1b.cpu` resident window
- the dominant policy on the measured surface is `cold_then_warm`, not serialized preload
- larger request windows increase the value of preserving the resident CPU cache state

Verification:
- `python3 -m unittest tests.test_resident_window_controller -v`
- controller queried directly against the checked-in surface on March 18, 2026
