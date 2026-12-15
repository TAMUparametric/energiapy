"""Verify representative-day receipts and the rail/grid comparison."""

from math import isclose

from .application_notebooks import run_application


def test_new_york_receives_the_load_after_both_transport_losses(tmp_path, monkeypatch):
    case = run_application("multilocation_hydrogen", tmp_path, monkeypatch)
    demand = case["demand"]
    for rates in (case["rail_rates"], case["combined_rates"]):
        assert all(
            isclose(a, b, abs_tol=1e-6)
            for a, b in zip(rates["Load (MW)"], demand, strict=True)
        )
        for t, load in enumerate(demand):
            block = rates.iloc[t]
            hydrogen_sent = block["Rail (t/h)"]
            power_sent = block["Grid (MW)"]
            cell = block["Fuel cell (MW)"]
            assert isclose(block["Vented (t/h)"], 0.03 * hydrogen_sent, abs_tol=1e-7)
            assert isclose(0.97 * hydrogen_sent, 0.05 * cell, abs_tol=1e-7)
            assert isclose(block["Lost (MW)"], 0.001 * power_sent, abs_tol=1e-7)
            assert isclose(cell + 0.999 * power_sent, load, abs_tol=1e-7)

    rail = case["rail"]
    combined = case["combined"]
    assert rail["Daily cost"] >= combined["Daily cost"] - 1e-6
    assert rail["houston rail"] + rail["san_diego rail"] > 0
    assert combined["houston grid"] + combined["san_diego grid"] > 0
    assert isclose(
        rail["houston rail"] + rail["san_diego rail"],
        case["block_hours"] * sum(demand) * 0.05 / 0.97,
        abs_tol=1e-6,
    )
