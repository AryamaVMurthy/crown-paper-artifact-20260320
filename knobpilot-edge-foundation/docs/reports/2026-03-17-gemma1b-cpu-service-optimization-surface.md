# Gemma1B CPU Service Optimization Surface

Date: `2026-03-17`

## Goal

Turn the cache-resident `Gemma1B CPU` service into an explicit optimization system by comparing measured service windows instead of isolated point results.

## Aggregated Surface

Surface builder:

- [build_gemma1b_cpu_service_optimization_surface.py](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/scripts/build_gemma1b_cpu_service_optimization_surface.py)

Surface artifact:

- [surface.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_service_optimization_surface_20260317/surface.json)
- [surface.md](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_service_optimization_surface_20260317/surface.md)

Included measured points:

1. `4` requests, default threads
2. `8` requests, `8` threads
3. `12` requests, `8` threads
4. `16` requests, `8` threads
5. `24` requests, `8` threads
6. `32` requests, `8` threads
7. `48` requests, `8` threads
8. `64` requests, `8` threads

## Best Measured Policy

- best request count: `64`
- best num cpu threads: `8`
- best preload-inclusive speedup: `16.050x`
- best report:
  - [req64 report.json](/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/reports/gemma1b_cpu_cache_resident_service_threads8_req64_20260317/report.json)

## Trend

Preload-inclusive speedup vs `nocache`:

- `4` requests, default threads: `9.503x`
- `8` requests, `8` threads: `12.245x`
- `12` requests, `8` threads: `13.512x`
- `16` requests, `8` threads: `14.226x`
- `24` requests, `8` threads: `14.925x`
- `32` requests, `8` threads: `15.377x`
- `48` requests, `8` threads: `15.887x`
- `64` requests, `8` threads: `16.050x`

Measured-only warm speedup vs `nocache` remained near the same ceiling:

- `4` requests: `16.612x`
- `8` requests: `16.911x`
- `12` requests: `16.941x`
- `16` requests: `16.932x`
- `24` requests: `16.826x`
- `32` requests: `16.846x`
- `48` requests: `16.884x`
- `64` requests: `16.812x`

## Interpretation

The service is now behaving like a clear optimization system:

- warm per-request latency is already close to saturated,
- the remaining gains come from better preload amortization,
- and `8` CPU threads plus a larger warm service window gives the best end-to-end result.

## Bounded Claim

This is the strongest measured end-to-end speedup in the current repo slice:

- `16.050x` preload-inclusive speedup over `nocache`

for the `Gemma1B CPU` cache-resident control service.

This remains a service-slice result, not a claim about the retained multimodal scheduler suite.
