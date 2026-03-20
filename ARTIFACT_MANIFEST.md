# Artifact Manifest

## GitHub Repository Copy

The GitHub repository copy contains:

- paper source and built PDF
- scheduler, simulator, runtime, and evaluation code
- scripts and tests
- benchmark directories
- measured reports and supporting docs
- coordination plans and reports
- third-party source trees present in the workspace

The following cache/build-only surfaces were intentionally excluded from both artifact copies:

- `.git/`
- `__pycache__/`
- `.pytest_cache/`
- `.mypy_cache/`
- `tmp/`
- `.runtime/`

## Complete Local Archive

The complete local archive also includes the oversized experiment/model payloads excluded from the GitHub repo copy.

Complete archive path:

- `/home/aryamavmurthy/work/multiagent-heterogenous/artifacts/crown-paper-artifact-complete-20260320.zip`

Complete extracted directory:

- `/home/aryamavmurthy/work/multiagent-heterogenous/artifacts/crown-paper-artifact-complete-20260320`

## Files Excluded From The GitHub Repo Copy Only

These files are present in the complete archive but omitted from the GitHub copy because they exceed GitHub's normal file-size limits:

- `knobpilot-edge-foundation/artifacts/models/FastVLM-0.5B.qualcomm.sm8750.auxmaskrope_runtime.litertlm`
- `knobpilot-edge-foundation/docs/reports/knobpilot_hardware_profile_sweep_measured_htp_20260316/surface.csv`
- `knobpilot-edge-foundation/docs/reports/knobpilot_knob_sweep_20260316/surface.csv`
- `knobpilot-edge-foundation/docs/reports/knobpilot_hardware_profile_sweep_measured_cache_20260316/surface.csv`
- `knobpilot-edge-foundation/docs/reports/knobpilot_hardware_profile_sweep_measured_vtcm_20260316/surface.csv`
- `knobpilot-edge-foundation/docs/reports/knobpilot_hardware_profile_sweep_measured_hvx_20260316/surface.csv`
- `knobpilot-edge-foundation/docs/reports/knobpilot_hardware_profile_sweep_20260316/surface.csv`

## Integrity

This manifest is intended to make the artifact boundary explicit. Nothing above is silently omitted.

