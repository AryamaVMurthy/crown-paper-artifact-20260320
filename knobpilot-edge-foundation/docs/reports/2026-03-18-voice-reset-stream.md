# March 18, 2026 Voice Reset-Stream Closure

## What changed

I promoted the retained `live_scheduler_streams_voice_reset_cold_20260316` artifact into a clean paper-facing report:

- [voice_reset_stream_20260318/report.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/voice_reset_stream_20260318/report.md)

I then folded that result into the repeated backend/state closure so `voice_assistant true_reset` is no longer a missing cell in the retained live-state matrix.

## Retained finding

- reset step count: `8`
- stable reset-stream manifest: `voice-assistant-hybrid-small`
- all reset-step regret zero: `true`
- mean reset-step latency: `674.421375 ms`

This is a bounded closure result. It is a reset-heavy live stream, not a standalone isolated repeated true-reset microbenchmark. That is enough to support the paper claim that the retained voice winner remains heterogeneous under reset disturbance.

## Why it matters for the paper

The paper can now state:

- repeated direct warm-state keeps the voice winner unchanged
- reset-heavy live voice execution also keeps the hybrid manifest unchanged with zero reset-step regret
- the remaining repeated live-state gap is concentrated in `multimodal_rag`, not in `voice_assistant`

## Verification

- `python3 -m unittest scripts.tests.test_build_voice_reset_stream_report scripts.tests.test_build_repeated_backend_state_report -v`
- `python3 -m py_compile scripts/build_voice_reset_stream_report.py scripts/build_repeated_backend_state_report.py scripts/tests/test_build_voice_reset_stream_report.py scripts/tests/test_build_repeated_backend_state_report.py`
- `python3 scripts/build_voice_reset_stream_report.py --output-dir docs/reports/voice_reset_stream_20260318`
- `python3 scripts/build_repeated_backend_state_report.py --output-dir docs/reports/repeated_backend_state_20260318`
