# Resident-Window Drift

Date: `2026-03-18`

## Goal

Move the paper from profile-based thermal pressure only to a direct long-window request-index stability check on the strongest retained cache-resident service result.

## Primary artifact

- [report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/resident_window_drift_20260318/report.md)

## Retained conclusion

Across the retained `32`, `48`, and `64` request Gemma1B CPU resident windows:

- `cold_then_warm` is front-loaded by the first warm-up request,
- but after excluding that first request, warm steady-state remains effectively flat,
- `preloaded_warm` is also effectively flat across the window,
- and `nocache` remains flat as well.

Representative retained result at `64` requests:

- `cold_then_warm` steady late/early ratio: `0.9941`
- `preloaded_warm` steady late/early ratio: `0.9965`
- `nocache` late/early ratio: `1.0032`

## Why it helps the paper

This makes the strongest cache-resident service result more defensible: the large speedup is not just a front-loaded artifact that collapses later in the request window.
