# End-to-End Completion Refresh (2026-03-16)

Date: `2026-03-16`

Execution workspace used for verification:
`/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation`

## Scope

This refresh run re-verified the full KnobPilot pipeline with:
- unit and script test suites
- non-live end-to-end pipeline
- live-device end-to-end pipeline
- live-device repeated holdout pipeline
- live mixed-stream scheduler run

## Commands Run

```bash
adb devices -l
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s scripts/tests -v
python3 scripts/run_knobpilot_end_to_end.py --output-dir docs/reports/knobpilot_end_to_end_20260316_refresh
python3 scripts/run_knobpilot_end_to_end.py --output-dir docs/reports/knobpilot_end_to_end_live_20260316_refresh --run-live-device
python3 scripts/run_knobpilot_end_to_end.py --output-dir docs/reports/knobpilot_end_to_end_live_holdout_20260316_refresh --run-live-device-holdout --live-repeat-count 2 --live-cooldown-seconds 5
python3 scripts/run_live_scheduler_streams.py --output-dir docs/reports/live_scheduler_streams_20260316_refresh --scenario default
```

## Fresh Verification Results

- Device connectivity: `PASS` (`b360f38e device`)
- Unit tests (`tests`): `PASS` (`86` tests)
- Script tests (`scripts/tests`): `PASS` (`77` tests)
- Non-live end-to-end: `PASS`
  - status surface: `docs/reports/knobpilot_end_to_end_20260316_refresh/status.md`
  - acceptance pass/fail: `22 / 0`
- Live-device end-to-end: `PASS`
  - status surface: `docs/reports/knobpilot_end_to_end_live_20260316_refresh/status.md`
  - acceptance pass/fail: `33 / 0`
  - live workload count: `3`
  - stage probe count: `7`
- Live-device holdout: `PASS`
  - status surface: `docs/reports/knobpilot_end_to_end_live_holdout_20260316_refresh/status.md`
  - acceptance pass/fail: `31 / 0`
  - holdout pass count: `2 / 2`
- Live scheduler stream (`default`): `PARTIAL`
  - report: `docs/reports/live_scheduler_streams_20260316_refresh/report.md`
  - `scheduler_support_cache_aware`: `PASS`, regret `0.0 ms`
  - `scheduler_support_cache_oblivious`: `PASS`, regret `0.0 ms`
  - `scheduler_support_oblivious`: `FAIL` (explicit runtime failure on unsupported plan selection)
  - `static_isolated_best`: `FAIL` (explicit `rc=139` segmentation fault on `step-004-vlm-repeat`)

## End-to-End Completion Status

The full pipeline is runnable and verified with fresh evidence, including live-device and repeated holdout runs. The remaining issues are explicit and non-silent:
- support-oblivious stream policy selects a non-feasible plan and fails on device
- one static stream policy run hits a FastVLM CPU segfault in a repeated VLM step

These are recorded as real negative results and are not masked by fallback logic.
