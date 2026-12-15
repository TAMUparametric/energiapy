"""Check all four carrier balances and the economic switch between gas prices."""

from math import isclose

from .application_notebooks import run_application


def test_industrial_hub_dispatch_and_gas_emissions(tmp_path, monkeypatch):
    """Credit CHP heat used on site and account only for purchased gas emissions."""
    hub = run_application("industrial_energy_hub", tmp_path, monkeypatch)
    power = (4, 6, 6, 4)
    heat = (3, 5, 5, 3)
    cooling = (2, 3, 3, 2)
    prices = (60, 150, 150, 60)

    for price, case in ((25, hub["low"]), (90, hub["high"])):
        q = case["activity"]
        gas, grid = case["gas"], case["grid"]
        for t in range(4):
            chp = q["chp"][t]
            boiler = q["boiler"][t]
            electric = q["electric_chiller"][t]
            absorption = q["absorption_chiller"][t]
            assert isclose(gas[t], 2.5 * chp + boiler / 0.9, abs_tol=1e-7)
            assert isclose(grid[t] + chp, power[t] + electric / 3, abs_tol=1e-7)
            assert isclose(
                1.125 * chp + boiler,
                heat[t] + absorption / 0.7,
                abs_tol=1e-7,
            )
            assert isclose(electric + absorption, cooling[t], abs_tol=1e-7)
            assert all(-1e-7 <= activity[t] <= 20 + 1e-7 for activity in q.values())

        cost = price * sum(gas) + sum(p * x for p, x in zip(prices, grid, strict=True))
        assert isclose(case["cost"], cost, abs_tol=1e-6)
        assert isclose(case["emissions"], 0.2 * sum(gas), abs_tol=1e-7)

    assert hub["high"]["cost"] > hub["low"]["cost"]
    assert isclose(sum(hub["low"]["grid"]), 0, abs_tol=1e-7)
    # At 90 only the peak grid tariff justifies CHP, up to the heat requirement.
    peak = 5 / 1.125
    for value, expected in zip(
        hub["high"]["activity"]["chp"],
        (0, peak, peak, 0),
        strict=True,
    ):
        assert isclose(value, expected, abs_tol=1e-7)
