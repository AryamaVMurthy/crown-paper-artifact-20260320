# Gemma1B Large Live Runner Status

**Date:** March 19, 2026

## What Was Added

The live-stream runner now has dedicated `Gemma1B` large-workload probe families:

- `gemma1b_large_voice_probe`
- `gemma1b_large_rag_probe`

These are wired through:

- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/run_live_scheduler_streams.py`

and are verified by:

- `/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/tests/test_run_live_scheduler_streams.py`

## What They Do

### `gemma1b_large_voice_probe`

- `scheduler_gemma1b_large_voice_only`
- `static_retained_voice`
- `static_large_gemma1b_npu`
- `static_large_gemma1b_cpu`

### `gemma1b_large_rag_probe`

- `scheduler_gemma1b_large_rag_probe`
- `static_retained_rag`
- `static_large_gemma1b_rag`

This gives the next-stage work a clean, non-ad-hoc path for live closure once the device environment is stable again.

## Live Execution Attempt

A first direct live voice probe was attempted with:

- retained voice winner
- large `Gemma1B` NPU voice lane
- large `Gemma1B` CPU voice lane

The run did **not** fail because of the scheduler or because of a Gemma1B correctness result. It failed earlier at the host-to-device boundary:

- `adb install -r .../app-debug.apk`
- error: `adb: no devices/emulators found`

Reproduction after the failed run:

- `adb shell pm list instrumentation` -> `adb: no devices/emulators found`
- `adb install -r ...app-debug.apk` -> `adb: no devices/emulators found`
- `adb devices -l` -> empty attached-device list

## Current Status

- runner path: ready
- tests: passing
- scheduler path: ready
- fresh live Gemma1B-large numbers: blocked by lost adb device connectivity

## Next Step

Once the device is visible again under `adb devices`, rerun:

- `voice_repeat_hot` with `--policy-family gemma1b_large_voice_probe`
- `rag_repeat_hot` with `--policy-family gemma1b_large_rag_probe`

Only update the paper if those runs produce stronger backed live evidence than the current retained cases.
