# Resident-Window Ablation

Date: `2026-03-18`

## Goal

Convert the Gemma1B CPU cache-resident service optimization surface into an explicit scheduler-style ablation:
- `nocache`
- lazy warm-window open (`cold_then_warm`)
- serialized preload (`preloaded_warm`, preload counted honestly)

The purpose is to answer the paper-critical question:

> if a scheduler decides to preserve a CPU resident window, should it open that window lazily on first use or pay serialized preload up front?

## Generated artifact

- [resident_window_ablation_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_window_ablation_20260318/report.md)

## Retained result

Across all retained request windows in the measured surface, the dominant policy is:

- `cold_then_warm`

This is true for every measured request window:
- `4`
- `8`
- `12`
- `16`
- `24`
- `32`
- `48`
- `64`

Representative rows:

- `4` requests:
  - `cold_then_warm`: `10.997x`
  - preload-inclusive `preloaded_warm`: `9.503x`
- `64` requests:
  - `cold_then_warm`: `16.228x`
  - preload-inclusive `preloaded_warm`: `16.050x`

## Paper-facing interpretation

This makes the scheduler mechanism cleaner:

1. CPU cache residency is still the strongest retained systems lever.
2. But the resident window should be opened lazily on the first request, not with serialized preload, unless true overlap exists.
3. The paper can therefore argue for a reuse-aware resident-window policy without claiming that serialized preload is a universal win.

That result is fully aligned with earlier negative evidence from stream scheduling: serialized preload is expensive when it is not overlapped.

## Verification

Executed:

```bash
python3 -m unittest scripts.tests.test_build_resident_window_ablation_report -v
python3 scripts/build_resident_window_ablation_report.py \
  --output-dir docs/reports/resident_window_ablation_20260318
```

Result:
- tests passed
- retained ablation report generated
