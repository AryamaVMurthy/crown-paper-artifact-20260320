# CROWN Policy Instantiation and Parameterization

- calibration samples: `18`
- planner objective: `objective_ms = base_total_latency_ms - profile_benefit_ms - future_cache_benefit_ms + memory_pressure_cost_ms`
- fitted memory penalty per MB: `0.469197`
- sparse family reduction: `21` -> `3`
- exact winner match rate: `1.0`
- planner p50 overhead: `0.166827` ms
- planner p95 overhead: `0.184826` ms

## Objective Terms

- `base_total_latency_ms`: HybridSimulator total latency estimate before scheduler-side benefits.
- `profile_benefit_ms`: Measured thread/cache/HTP/VTCM benefit selected from the retained curve banks.
- `future_cache_benefit_ms`: Predicted reuse benefit from keeping a stage resident across upcoming requests.
- `memory_pressure_cost_ms`: Projected cost of resident-memory overflow under the current memory headroom.

## Resident Decision Rules

- `reuse_density = matching_upcoming_stage_occurrences / len(upcoming_stage_ids)`
- `horizon_factor = 1 / (1 + next_reuse_index)`
- `future_cache_benefit_ms = warm_value_ms * reuse_density * horizon_factor`
- `future_cache_benefit_ms += min(bounded_slack_ms, warm_value_ms) * 0.05`
- `lease_decay_factor = max(0.25, 1 / (1 + lease_age_ms / max(25.0, warm_value_ms)))`
- `queue_repeat_bonus_ms = warm_value_ms * queue_repeat_density * 0.05`
- `memory_pressure_cost_ms = overflow_mb * memory_penalty_per_mb`
- `queue_pressure_cost_ms = max(0, queue_depth - 1) * 5.0`
- `thermal_pressure_cost_ms = max(0, 1 - thermal_headroom) * 40.0`
- `age_pressure_cost_ms = max(0, lease_age_ms - max(25.0, warm_value_ms * 0.1)) * 0.02`
- `lease_margin_ms = future_cache_benefit_ms - (memory_pressure_cost_ms + queue_pressure_cost_ms + thermal_pressure_cost_ms + age_pressure_cost_ms)`
- `keep_resident = stage_is_preservable and lease_margin_ms > 0`
- `lease_action = evict if not keep_resident; hold if lease_age_ms <= max(25.0, warm_value_ms * 0.1); renew otherwise`

## Preload Gate

- defaults: queue depth `0`, thermal headroom `0.0`, net benefit `0.0` ms
- hard suppression: `queue_depth >= 3 and thermal_headroom < 0.55`
- benefit rule: `net_benefit_ms = stage_warm_value_ms * reuse_density * repeat_horizon_discount * lease_decay_factor - memory_cost_ms`

## Planner Overhead

| workload | manifests | p50 ms | p95 ms | max ms |
| --- | ---: | ---: | ---: | ---: |
| vlm_one_shot | 2 | 0.049759 | 0.061758 | 0.133204 |
| voice_assistant | 5 | 0.178151 | 0.186966 | 0.21229 |
| multimodal_rag | 3 | 0.166827 | 0.176588 | 0.203106 |

## Phase Ownership Rows

| workload / regime | backend family | manifest | speedup |
| --- | --- | --- | ---: |
| gemma1b_cpu_resident_window / warm_resident | cpu | gemma1b.cpu.resident_window | 16.050009 |
| multimodal_rag / cold_cache | heterogeneous_npu_cpu_npu | multimodal-rag-mixed-cpu | 1.267771 |
| vlm_one_shot / cold_cache | cpu | vlm-one-shot-cpu-small | 1.0 |
| vlm_one_shot / true_reset | npu_only | vlm-one-shot-npu-small | 1.0 |
| vlm_one_shot / warm_cache | npu_only | vlm-one-shot-npu-small | 1.001867 |
| voice_assistant / cold_cache | heterogeneous_cpu_npu | voice-assistant-hybrid-small | 2.286133 |

## NPU Combo Bank

| stage | baseline combo | best combo | best speedup |
| --- | --- | --- | ---: |
| gemma1b.npu | burst+0 MB | burst+0 MB | 1.0 |
| gemma270.npu | default+0 MB | burst+0 MB | 6.301826 |
