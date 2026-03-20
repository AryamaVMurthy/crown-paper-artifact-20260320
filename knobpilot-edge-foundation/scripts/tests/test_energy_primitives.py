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
    _ensure_idle_baseline,
)


def test_compute_energy_meta_normal():
    pre = (1500.0, 9_000_000.0)
    post = (1600.0, 9_100_000.0)
    idle = (200.0, 9_000_000.0)
    result = _compute_energy_meta(pre, post, duration_s=1.0, idle=idle)
    assert result["energy_available"] is True
    assert result["energy_mj"] is not None
    assert result["mean_power_mw"] is not None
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
    # gross_mw = 1500 * 9_000_000 * 1e-9 = 13.5 mW, energy_mj = 13.5 * 2 = 27.0
    assert abs(result["energy_mj"] - 27.0) < 0.1


def test_compute_energy_meta_clamps_implausible():
    pre = (100_000_000.0, 9_000_000.0)
    post = (100_000_000.0, 9_000_000.0)
    result = _compute_energy_meta(pre, post, duration_s=1.0, idle=None)
    assert result["energy_available"] is False


def test_read_power_sample_returns_tuple_or_none():
    result = _read_power_sample()
    assert result is None or (
        isinstance(result, tuple)
        and len(result) == 2
        and all(isinstance(v, float) and v >= 0 for v in result)
    )


def test_compute_energy_meta_idle_exceeds_gross_clamps_to_zero():
    # When idle power exceeds gross, net should be clamped to 0 (not negative)
    pre = (500.0, 9_000_000.0)   # 500 μA, 9V → gross = 4.5 mW
    post = (500.0, 9_000_000.0)
    idle = (1000.0, 9_000_000.0)  # 1000 μA idle → idle_mw = 9.0 mW > gross
    result = _compute_energy_meta(pre, post, duration_s=1.0, idle=idle)
    assert result["energy_available"] is True
    assert result["mean_power_mw"] == 0.0
    assert result["energy_mj"] == 0.0


def test_ensure_idle_baseline_is_idempotent():
    """Calling _ensure_idle_baseline twice must not raise and the captured flag stays True."""
    import executor.device_workloads as dw
    # Reset state for test isolation
    dw._IDLE_BASELINE_CAPTURED = False
    dw._IDLE_BASELINE = None
    # First call — captures (or skips gracefully if device not connected)
    _ensure_idle_baseline()
    assert dw._IDLE_BASELINE_CAPTURED is True
    # Second call — must be idempotent (no re-sampling)
    baseline_after_first = dw._IDLE_BASELINE
    _ensure_idle_baseline()
    assert dw._IDLE_BASELINE == baseline_after_first  # unchanged
    # Restore original state
    dw._IDLE_BASELINE_CAPTURED = False
    dw._IDLE_BASELINE = None


if __name__ == "__main__":
    import unittest
    # Run tests manually
    tests = [
        test_compute_energy_meta_normal,
        test_compute_energy_meta_none_pre,
        test_compute_energy_meta_none_post,
        test_compute_energy_meta_no_idle_uses_gross,
        test_compute_energy_meta_clamps_implausible,
        test_read_power_sample_returns_tuple_or_none,
    ]
    passed = 0
    failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS {t.__name__}")
            passed += 1
        except Exception as e:
            print(f"  FAIL {t.__name__}: {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
    if failed:
        raise SystemExit(1)
