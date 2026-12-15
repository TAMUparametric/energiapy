"""Check the battery's hourly energy balances and the cost of terminal stock."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_storage_limits_apply_to_each_hour_and_reserve_is_purchased(tmp_path, monkeypatch):
    """Four cheap MWh displace 3.6 expensive MWh. Keeping three more costs 30.03."""
    case = run_application("storage_chronology", tmp_path, monkeypatch)
    prices = [100, 10, 100, 100, 10, 10]
    for label, target in (("empty", 0), ("reserve", 3)):
        result = case[label]
        bought, charged, discharged, stored = (
            result[column].to_numpy()
            for column in ("Purchases", "Charge", "Discharge", "Inventory")
        )
        assert np.allclose(bought + discharged - charged, 3)
        assert np.allclose(np.diff(stored, prepend=0), charged - discharged / 0.9)
        for values, cap in ((bought, 20), (charged, 4), (discharged, 4), (stored, 8)):
            assert np.all(values >= -1e-7)
            assert np.all(values <= cap + 1e-7)
        assert isclose(stored[-1], target, abs_tol=1e-7)
        assert isclose(0.9 * charged.sum(), discharged.sum() + 0.9 * target, abs_tol=1e-7)
        cost = np.dot(prices, bought) + 0.01 * (charged.sum() + discharged.sum())
        assert isclose(cost, case[f"{label}_cost"], abs_tol=1e-6)

    assert isclose(case["reserve"]["Charge"].sum(), 7, abs_tol=1e-7)
    empty = 3 * sum(prices) + 4 * 10 - 3.6 * 100 + 0.01 * (4 + 3.6)
    assert isclose(case["empty_cost"], empty, abs_tol=1e-6)
    assert isclose(case["reserve_cost"], empty + 30.03, abs_tol=1e-6)
    assert case["reserve_cost"] > case["empty_cost"] + 1e-6
