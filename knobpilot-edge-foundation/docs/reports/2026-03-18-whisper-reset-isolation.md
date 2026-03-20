# Whisper Reset Isolation

Date: March 18, 2026

## Goal

Check whether the `voice_assistant` first-step failures in the guarded holdout came from:

- the cache-aware scheduler, or
- the Whisper instrumentation reset path itself

## Experiment

Run the Whisper instrumentation test bundle directly on device in two modes:

1. with explicit reset:
   - `adb shell am force-stop com.qidk.fastvlm`
   - `adb shell pm clear com.qidk.fastvlm`
   - then `adb shell am instrument ...`
2. without explicit reset:
   - launch the instrumentation directly

Repeated runs:

- `3` with reset
- `3` without reset

Artifact:

- `docs/reports/whisper_reset_isolation_20260318/summary.json`

## Result

With explicit reset:

- `3/3` runs completed successfully
- instrumentation stdout ended with:
  - `OK (2 tests)`

Without explicit reset:

- `3/3` runs returned:
  - `shortMsg=Process crashed.`

## Decision

Keep:

- the explicit Whisper app reset path before instrumentation

Do not blame on the scheduler:

- the earlier guarded `voice_repeat_hot` holdout failures

Reason:

- direct isolation shows the reset path is required for a clean Whisper instrumentation launch
- the guarded holdout failures are better explained as transient app / instrumentation instability, especially because the same first-step failure also appeared under the matched legacy scheduler
