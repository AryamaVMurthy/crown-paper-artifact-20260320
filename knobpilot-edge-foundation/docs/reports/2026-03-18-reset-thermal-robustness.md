# Reset/Thermal Robustness Synthesis

Date: `2026-03-18`

## Goal

Separate three evidence types that had started to blur together in the paper draft:

1. direct live cold/warm winners,
2. direct repeated true-reset winners,
3. modeled warm-cache and thermal-pressure hardware-profile headroom.

## Retained conclusion

The retained data does **not** support a blanket claim that warm state flips the FastVLM winner to NPU in direct live execution. The cleaner statement is:

- direct isolated warm-state still leaves `vlm_one_shot` on `cpu`,
- direct repeated `true_reset` narrowly flips `vlm_one_shot` to `npu_only`,
- modeled warm-cache profile search shows a much larger `npu_only` headroom region,
- `voice_assistant` remains `heterogeneous_cpu_npu` across direct warm-state and modeled thermal-pressure surfaces.

## Primary artifacts

- [report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/reset_thermal_robustness_20260318/report.md)
- [report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/reset_thermal_robustness_20260318/report.json)
- [rows.csv](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/reset_thermal_robustness_20260318/rows.csv)

## Why this matters for the paper

This synthesis makes the heterogeneous/cache/scheduling story more defensible:

- it prevents the paper from overstating direct warm-state NPU wins,
- it preserves the stronger state-dependent claim that `true_reset` and cache-hot profile headroom can change the best backend family,
- it gives the paper a clean robustness surface without mixing measured live rows with modeled profile rows silently.
