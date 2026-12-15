"""Test hourly dispatch, commitment and changes from the initial off state."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_high_load_is_bounded_by_both_adjacent_low_hours(tmp_path, monkeypatch):
    """The hour before the peak limits the rise and the hour after it limits the fall."""
    case = run_application("flexible_dispatch", tmp_path, monkeypatch)
    demand = [2, 2, 8, 8, 2, 2]
    for label, limit in (("free", 8), ("limited", 2)):
        thermal = case[label]
        backup = case[f"{label}_grid"]
        on = case[f"{label}_on"]
        starts = case[f"{label}_start"]
        assert np.allclose(thermal + backup, demand)
        assert np.max(np.abs(np.diff(thermal, prepend=0))) <= limit + 1e-7
        assert np.all(thermal >= 2 * on - 1e-7)
        assert np.all(thermal <= 8 * on + 1e-7)
        np.testing.assert_allclose(on, np.ones(6), rtol=1e-7, atol=1e-6)
        transitions = np.maximum(0, np.diff(on, prepend=0))
        np.testing.assert_allclose(starts, transitions, rtol=1e-7, atol=1e-6)
        cost = 20 * thermal.sum() + 150 * backup.sum() + 30 * transitions.sum()
        assert isclose(case[f"{label}_cost"], cost, abs_tol=1e-6)

    np.testing.assert_allclose(case["limited"], [2, 2, 4, 4, 2, 2], rtol=1e-7, atol=1e-6)
    np.testing.assert_allclose(case["limited_grid"], [0, 0, 4, 4, 0, 0], rtol=1e-7, atol=1e-6)
    assert isclose(case["free_cost"], 20 * 24 + 30, abs_tol=1e-6)
    assert isclose(case["limited_cost"], 20 * 16 + 150 * 8 + 30, abs_tol=1e-6)
    assert case["limited_cost"] > case["free_cost"]
