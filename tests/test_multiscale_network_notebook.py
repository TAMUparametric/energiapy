"""Check the two-hour budgets, regional totals and lossless hydrogen routes."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_daily_budgets_and_both_ends_of_each_route(tmp_path, monkeypatch):
    """The cheaper origin supplies ten tonnes. Several hourly splits cost the same."""
    case = run_application("multiscale_network", tmp_path, monkeypatch)
    m = case["m"]
    demand = [3, 5, 4, 2]
    a, b = case["a"], case["b"]
    assert np.allclose(a + b, demand)
    assert np.allclose(case["delivered"].output(aslist=True), demand)
    assert np.allclose(case["west_total"].output(aslist=True), a)
    assert np.allclose(case["east_total"].output(aslist=True), b)
    assert np.allclose(case["country_total"].output(aslist=True), a + b)
    assert np.allclose(a.reshape(2, 2).sum(axis=1), [6, 4])

    for origin, distance, expected in ((m.a, 10, [6, 4]), (m.b, 100, [2, 2])):
        route = origin - m.market
        assert route.source is origin
        assert route.sink is m.market
        assert route.dist == distance
        name = origin.name
        hourly = np.array(case["production"][name].output(aslist=True))
        flow = case["shipping"][name].output(aslist=True)
        assert np.all(hourly >= -1e-7)
        assert np.all(hourly <= 5 + 1e-7)
        assert np.allclose(hourly, flow)
        assert np.allclose(case["sent"][name], flow)
        assert np.allclose(case["received"][name], flow)
        daily = case["daily_output"][name].output(aslist=True)
        assert np.allclose(daily, hourly.reshape(2, 2).sum(axis=1))
        np.testing.assert_allclose(daily, expected, rtol=1e-7, atol=1e-6)

    np.testing.assert_allclose([sum(a), sum(b)], [10, 4], rtol=1e-7, atol=1e-6)
    np.testing.assert_allclose(case["bill"].loc["Total"], [220, 50], rtol=1e-7, atol=1e-6)
    assert isclose(m.program.active_objective.X, 270, abs_tol=1e-6)
