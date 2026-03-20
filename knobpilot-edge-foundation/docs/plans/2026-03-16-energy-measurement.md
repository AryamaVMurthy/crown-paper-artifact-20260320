# Energy/Power Measurement Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add on-AC sysfs energy measurement (mJ, mW) to all SM8750 benchmark runs via idle-baseline-subtracted current_now × voltage_now bookending.

**Architecture:** A `_read_power_sample()` primitive reads `/sys/class/power_supply/battery/current_now` + `voltage_now` from the device via a single ADB compound shell command. A module-level lazy idle baseline (3 samples × 0.5s) is captured once per process before any binary runs. Each `_run_*` function in `device_workloads.py` samples before and after `_run_adb_shell()`, computes `net_power_mw = gross - idle`, and stores `energy_mj` / `mean_power_mw` in `DeviceStageResult.metadata`. `CalibrationSample` gains two optional fields so energy flows into the simulator calibration pipeline.

**Tech Stack:** Python 3, subprocess/adb, Android sysfs power_supply, existing LiteRT benchmark infrastructure.

---

### Task 1: Energy primitives in `device_workloads.py`

**Files:**
- Modify: `executor/device_workloads.py` — add primitives after imports
- Test: `scripts/tests/test_energy_primitives.py`

**Step 1: Write failing tests**

Create `scripts/tests/test_energy_primitives.py`:

```python
"""Tests for energy measurement primitives in device_workloads."""
from __future__ import annotations
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from executor.device_workloads import (
    _compute_energy_meta,
    _read_power_sample,
)


def test_compute_energy_meta_normal():
    pre = (1500.0, 9_000_000.0)   # 1500 μA, 9V
    post = (1600.0, 9_100_000.0)
    idle = (200.0, 9_000_000.0)   # 200 μA idle
    result = _compute_energy_meta(pre, post, duration_s=1.0, idle=idle)
    assert result["energy_available"] is True
    assert result["energy_mj"] is not None
    assert result["mean_power_mw"] is not None
    # gross current = (1500+1600)/2 = 1550 μA, gross voltage = (9_000_000+9_100_000)/2 = 9_050_000 μV
    # gross_mw = 1550 * 9_050_000 * 1e-9 = 14.0275
    # idle_mw = 200 * 9_000_000 * 1e-9 = 1.8
    # net_mw ≈ 12.23, energy_mj ≈ 12.23
    assert 10.0 < result["mean_power_mw"] < 20.0


def test_compute_energy_meta_none_pre():
    result = _compute_energy_meta(None, (1000.0, 9_000_000.0), duration_s=1.0, idle=None)
    assert result["energy_available"] is False
    assert result["energy_mj"] is None
    assert result["mean_power_mw"] is None


def test_compute_energy_meta_none_post():
    result = _compute_energy_meta((1000.0, 9_000_000.0), None, duration_s=1.0, idle=None)
    assert result["energy_available"] is False


def test_compute_energy_meta_no_idle_uses_gross():
    pre = (1500.0, 9_000_000.0)
    post = (1500.0, 9_000_000.0)
    result = _compute_energy_meta(pre, post, duration_s=2.0, idle=None)
    assert result["energy_available"] is True
    # gross_mw = 1500 * 9_000_000 * 1e-9 = 13.5 mW
    # energy_mj = 13.5 * 2.0 = 27.0
    assert abs(result["energy_mj"] - 27.0) < 0.1


def test_compute_energy_meta_clamps_implausible():
    # 200_000 mJ for 1 second is 200W — implausible, should be None
    pre = (100_000_000.0, 9_000_000.0)  # 100A — clearly wrong
    post = (100_000_000.0, 9_000_000.0)
    result = _compute_energy_meta(pre, post, duration_s=1.0, idle=None)
    assert result["energy_available"] is False


def test_read_power_sample_returns_tuple_or_none():
    # Live test — just verify the return type contract
    result = _read_power_sample()
    assert result is None or (
        isinstance(result, tuple)
        and len(result) == 2
        and all(isinstance(v, float) and v >= 0 for v in result)
    )
```

**Step 2: Run to verify failure**

```bash
REPO=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
PYTHONPATH="$REPO" python3 "$REPO/scripts/tests/test_energy_primitives.py"
```
Expected: `ImportError: cannot import name '_compute_energy_meta'`

**Step 3: Add primitives to `executor/device_workloads.py`**

Add after the existing imports (after `import time`, before the constants), approximately at line 10:

```python
# ── Energy measurement primitives ──────────────────────────────────────────
import statistics as _statistics

_POWER_SYSFS_CMD = (
    "cat /sys/class/power_supply/battery/current_now "
    "&& cat /sys/class/power_supply/battery/voltage_now"
)
_IDLE_BASELINE: tuple[float, float] | None = None
_IDLE_BASELINE_CAPTURED: bool = False


def _read_power_sample() -> tuple[float, float] | None:
    """Read (|current_uA|, voltage_uV) from device sysfs. Returns None on any failure."""
    try:
        result = subprocess.run(
            ["adb", "shell", _POWER_SYSFS_CMD],
            capture_output=True, text=True, timeout=5, check=False,
        )
        lines = result.stdout.strip().split()
        if len(lines) < 2:
            return None
        current_uA = abs(float(lines[0]))
        voltage_uV = abs(float(lines[1]))
        if current_uA == 0.0 or voltage_uV == 0.0:
            return None
        return (current_uA, voltage_uV)
    except Exception:
        return None


def _ensure_idle_baseline() -> None:
    """Capture idle power baseline once per process. Call before first benchmark run."""
    global _IDLE_BASELINE, _IDLE_BASELINE_CAPTURED
    if _IDLE_BASELINE_CAPTURED:
        return
    _IDLE_BASELINE_CAPTURED = True
    samples: list[tuple[float, float]] = []
    for _ in range(3):
        s = _read_power_sample()
        if s is not None:
            samples.append(s)
        time.sleep(0.5)
    if len(samples) >= 2:
        _IDLE_BASELINE = (
            _statistics.mean(s[0] for s in samples),
            _statistics.mean(s[1] for s in samples),
        )


def _compute_energy_meta(
    pre: tuple[float, float] | None,
    post: tuple[float, float] | None,
    duration_s: float,
    idle: tuple[float, float] | None = None,
) -> dict[str, object]:
    """Compute energy metadata from bookend power samples.

    Args:
        pre: (|current_uA|, voltage_uV) before binary run.
        post: (|current_uA|, voltage_uV) after binary run.
        duration_s: Wall-clock duration of the run in seconds.
        idle: Optional idle baseline (|current_uA|, voltage_uV).

    Returns dict with keys: energy_available (bool), energy_mj, mean_power_mw.
    """
    if pre is None or post is None:
        return {"energy_available": False, "energy_mj": None, "mean_power_mw": None}
    current_uA = (pre[0] + post[0]) / 2.0
    voltage_uV = (pre[1] + post[1]) / 2.0
    gross_mw = current_uA * voltage_uV * 1e-9
    if idle is not None:
        idle_mw = idle[0] * idle[1] * 1e-9
        net_mw = max(0.0, gross_mw - idle_mw)
    else:
        net_mw = gross_mw
    energy_mj = net_mw * duration_s
    if energy_mj < 0.0 or energy_mj > 100_000.0:
        return {"energy_available": False, "energy_mj": None, "mean_power_mw": None}
    return {
        "energy_available": True,
        "energy_mj": round(energy_mj, 3),
        "mean_power_mw": round(net_mw, 3),
    }
# ── End energy primitives ───────────────────────────────────────────────────
```

**Step 4: Run tests to verify pass**

```bash
REPO=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
PYTHONPATH="$REPO" python3 "$REPO/scripts/tests/test_energy_primitives.py"
```
Expected: All 6 tests pass.

---

### Task 2: Add energy fields to `CalibrationSample`

**Files:**
- Modify: `simulator/model.py:27-38`

**Step 1: Add two optional fields** (no test needed — dataclass field addition, existing tests confirm no regression)

In `simulator/model.py`, change `CalibrationSample`:
```python
@dataclass(frozen=True)
class CalibrationSample:
    stage_id: str
    backend: str
    variant_id: str = DEFAULT_CALIBRATION_VARIANT_ID
    measurement_kind: str = "stage_total_latency_ms"
    latency_ms: float | None = None
    peak_memory_mb: float | None = None
    transfer_mb: float | None = None
    quality_score: float | None = None
    cold_load_penalty_ms: float | None = None
    source: str = ""
    energy_mj: float | None = None
    mean_power_mw: float | None = None
```

**Step 2: Verify existing tests still pass**

```bash
REPO=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
PYTHONPATH="$REPO" python3 "$REPO/scripts/tests/test_run_live_scheduler_streams.py"
PYTHONPATH="$REPO" python3 "$REPO/scripts/tests/test_run_live_device_gemma270_npu_cache_sweep.py"
```
Expected: All pass.

---

### Task 3: Instrument `_run_fastvlm_cpu` and `_run_fastvlm_npu`

**Files:**
- Modify: `executor/device_workloads.py:1673-1780` (the two FastVLM runners)

Both functions already use `started = time.monotonic()` / `elapsed_ms`. Wrap the `_run_adb_shell` call with energy bookends.

**For `_run_fastvlm_npu` (line ~1701)** — replace:
```python
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=600)
    elapsed_ms = (time.monotonic() - started) * 1000.0
```
with:
```python
    _ensure_idle_baseline()
    _pre_energy = _read_power_sample()
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=600)
    elapsed_ms = (time.monotonic() - started) * 1000.0
    _post_energy = _read_power_sample()
    _energy_meta = _compute_energy_meta(_pre_energy, _post_energy, elapsed_ms / 1000.0, idle=_IDLE_BASELINE)
```
And in the returned `DeviceStageResult` metadata dict, spread `_energy_meta`:
```python
    return DeviceStageResult(
        ...
        metadata={
            **parsed,
            "benchmark_latency_ms": float(parsed["latency_ms"]),
            "wall_latency_ms": elapsed_ms,
            **_energy_meta,
        },
    )
```

**For `_run_fastvlm_cpu` (line ~1751)** — same pattern, `timeout_sec=900`.

**Step 1: Verify with a smoke test**

```bash
REPO=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
PYTHONPATH="$REPO" python3 -c "
from pathlib import Path
from executor.device_workloads import _run_fastvlm_npu, DEFAULT_FASTVLM_IMAGE
import tempfile, pathlib
with tempfile.TemporaryDirectory() as d:
    result = _run_fastvlm_npu(
        log_path=Path(d) / 'smoke.log',
        image_host_path=DEFAULT_FASTVLM_IMAGE,
    )
    print('energy_available:', result.metadata.get('energy_available'))
    print('energy_mj:', result.metadata.get('energy_mj'))
    print('mean_power_mw:', result.metadata.get('mean_power_mw'))
"
```
Expected: energy_available=True, energy_mj=some float ~10000-60000, mean_power_mw=some float ~1000-10000.

---

### Task 4: Instrument `_run_gemma270_cpu` and `_run_gemma270_npu`

**Files:**
- Modify: `executor/device_workloads.py:1919-2062`

These functions do NOT have a `started = time.monotonic()` wrapping `_run_adb_shell`. Add wall-clock timing for energy purposes alongside the existing stats-based latency.

**For `_run_gemma270_cpu` (line ~1955)** — replace:
```python
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=300)
    elapsed_ms = (time.monotonic() - started) * 1000.0
```
with:
```python
    _ensure_idle_baseline()
    _pre_energy = _read_power_sample()
    started = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=300)
    elapsed_ms = (time.monotonic() - started) * 1000.0
    _post_energy = _read_power_sample()
    _energy_meta = _compute_energy_meta(_pre_energy, _post_energy, elapsed_ms / 1000.0, idle=_IDLE_BASELINE)
```
And add `**_energy_meta` to the returned metadata dict.

**For `_run_gemma270_npu` (line ~2038)** — this function does NOT have `started = time.monotonic()`. Add it:
```python
    _ensure_idle_baseline()
    _pre_energy = _read_power_sample()
    _wall_start = time.monotonic()
    output = _run_adb_shell(command, log_path=log_path, timeout_sec=300)
    _wall_elapsed_s = time.monotonic() - _wall_start
    _post_energy = _read_power_sample()
    _energy_meta = _compute_energy_meta(_pre_energy, _post_energy, _wall_elapsed_s, idle=_IDLE_BASELINE)
```
Add `**_energy_meta` to the returned metadata dict.

**Step 1: Smoke test**

```bash
REPO=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
PYTHONPATH="$REPO" python3 -c "
from pathlib import Path
from executor.device_workloads import _run_gemma270_npu
import tempfile
with tempfile.TemporaryDirectory() as d:
    result = _run_gemma270_npu(log_path=Path(d)/'smoke.log', prompt='Reply exactly with OK.')
    print('energy_available:', result.metadata.get('energy_available'))
    print('energy_mj:', result.metadata.get('energy_mj'))
    print('mean_power_mw:', result.metadata.get('mean_power_mw'))
"
```
Expected: energy_available=True, energy_mj and mean_power_mw are non-null floats.

---

### Task 5: Update report `write_report()` functions to emit energy columns

**Files:**
- Modify: `scripts/run_live_device_gemma270_npu_cache_sweep.py` — `_render_markdown`, `_render_html`
- Modify: `scripts/run_live_device_gemma270_cpu_cache_sweep.py` — same
- Modify: `scripts/run_live_device_fastvlm_reset_state_study.py` — `write_report`

**Pattern for each script**: Add `energy_mj` and `mean_power_mw` columns to the markdown table and HTML table in `write_report()` / `_render_markdown()` / `_render_html()`. The values come from `row["metadata"].get("energy_mj")` or `row.get("energy_mj")` depending on how the row is built.

For `run_live_device_gemma270_npu_cache_sweep.py`, rows already have a `metadata` key — add to `_render_markdown`:
```python
# In table header line, add two columns:
"| cache_state | status | latency_ms | energy_mj | mean_power_mw | response_text | log_path |",
"| --- | --- | --- | --- | --- | --- | --- |",
# In each row:
f"| {row['cache_state']} | {row['status']} | {row['latency_ms']} "
f"| {row.get('energy_mj')} | {row.get('mean_power_mw')} "
f"| {row['response_text']} | {row['log_path']} |"
```

Also propagate energy from `DeviceStageResult.metadata` into the sweep row dict in `run_npu_cache_sweep()`:
```python
rows.append({
    "cache_state": cache_state,
    "status": result.status,
    "latency_ms": result.latency_ms,
    "energy_mj": result.metadata.get("energy_mj"),
    "mean_power_mw": result.metadata.get("mean_power_mw"),
    "energy_available": result.metadata.get("energy_available", False),
    "response_text": result.response_text,
    "log_path": result.log_path,
    "metadata": result.metadata,
})
```

Apply the same pattern to `run_live_device_gemma270_cpu_cache_sweep.py` and `run_live_device_fastvlm_reset_state_study.py`.

---

### Task 6: Re-run all existing sweeps with energy measurement

Run each sweep to fresh output directories and capture measured energy data.

**6a — NPU cache sweep (Gemma270 NPU):**
```bash
REPO=/home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation
PYTHONPATH="$REPO" python3 "$REPO/scripts/run_live_device_gemma270_npu_cache_sweep.py" \
  --output-dir "$REPO/tmp/npu_cache_sweep_energy_20260316"
```
Verify: `report.json` rows have non-null `energy_mj` and `mean_power_mw`.

**6b — CPU cache sweep (Gemma270 CPU):**
```bash
PYTHONPATH="$REPO" python3 "$REPO/scripts/run_live_device_gemma270_cpu_cache_sweep.py" \
  --output-dir "$REPO/tmp/cpu_cache_sweep_energy_20260316"
```

**6c — FastVLM reset state study:**
```bash
PYTHONPATH="$REPO" python3 "$REPO/scripts/run_live_device_fastvlm_reset_state_study.py" \
  --output-dir "$REPO/tmp/reset_state_energy_20260316" \
  --repeat-count 3
```

**6d — VLM reset-cold stream holdout:**
```bash
PYTHONPATH="$REPO" python3 "$REPO/scripts/run_live_scheduler_streams.py" \
  --scenario vlm_reset_cold --repeat-count 3 \
  --output-dir "$REPO/tmp/reset_stream_energy_20260316"
```

**6e — FastVLM warm state study:**
```bash
PYTHONPATH="$REPO" python3 "$REPO/scripts/run_live_device_fastvlm_warm_state_study.py" \
  --output-dir "$REPO/tmp/fastvlm_warm_energy_20260316"
```

For each run, confirm `energy_available: true` in at least one row.

---

### Task 7: Update paper with energy data

**Files:**
- Modify: `docs/papers/sm8750_cases_20260316/main.tex`

**7a — Add mean_power_mw column to Table 5 (tab:knobs)**

Change the column spec from 5 columns to 6, add "Mean power (mW)" as the 4th column:
```latex
\begin{tabularx}{\columnwidth}{>{\bfseries}p{0.19\columnwidth}p{0.12\columnwidth}p{0.12\columnwidth}p{0.09\columnwidth}p{0.09\columnwidth}Y}
\toprule
Experiment & Baseline & Best observed & Gain & Mean power (mW) & Interpretation \\
```
Fill in measured mean_power_mw values from run outputs.

**7b — Add energy column to reset-state Table 6 (tab:reset)**

Add "Mean energy/step (mJ)" column to the "after fix" rows. Values from the stream holdout run.

**7c — New subsection "Energy efficiency and the CPU/NPU tradeoff"**

After Section 7.5, add:
```latex
\tightsubsection{Energy efficiency and the CPU/NPU tradeoff}
Table~\ref{tab:energy} shows measured mean power and per-run energy for each retained backend
configuration. Energy and latency are [aligned / not perfectly aligned — fill from data].
The dominant finding is [fill from data — e.g., "NPU draws Xmw less than CPU for VLM inference,
so routing stream-reset steps to NPU improves both latency and energy efficiency."]
```

**7d — New Table: Energy profile (tab:energy)**

```latex
\begin{table}[H]
\centering
\scriptsize
\setlength{\tabcolsep}{4pt}
\rowcolors{2}{Panel}{white}
\begin{tabularx}{\columnwidth}{>{\bfseries}p{0.20\columnwidth}p{0.08\columnwidth}p{0.13\columnwidth}p{0.13\columnwidth}p{0.13\columnwidth}Y}
\toprule
Experiment & Backend & Mean latency (ms) & Mean energy (mJ) & Mean power (mW) & Efficiency note \\
\midrule
FastVLM one-shot (cold reset) & CPU & 5640 & TBD & TBD & — \\
FastVLM one-shot (cold reset) & NPU & 5637 & TBD & TBD & — \\
Gemma270 inference & CPU (nocache) & 1546.96 & TBD & TBD & — \\
Gemma270 inference & CPU (warm) & 749.72 & TBD & TBD & — \\
Gemma270 inference & NPU & 51.53 & TBD & TBD & — \\
\bottomrule
\end{tabularx}
\caption{Energy profile of retained benchmark configurations. All measurements on-device, on-AC power with idle-baseline subtraction.}
\label{tab:energy}
\end{table}
```
Replace TBD values with measured results from Task 6.

**7e — Compile and verify**
```bash
cd /home/aryamavmurthy/.config/superpowers/worktrees/sm8750-edge-ai-lab/knobpilot-edge-foundation/docs/papers/sm8750_cases_20260316
pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex
```
Expected: Clean compile, no errors, PDF updated.
