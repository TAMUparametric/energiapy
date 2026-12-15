"""Check the two contracted deliveries in the Houston design example."""

from math import isclose

from .application_notebooks import run_application


def test_houston_delivers_electricity_and_six_tonnes(tmp_path, monkeypatch):
    case = run_application("houston_design", tmp_path, monkeypatch)
    power = case["served_power"].output(aslist=True)
    hydrogen = case["served_hydrogen"].output(aslist=True)
    assert all(
        isclose(x, y, abs_tol=1e-6)
        for x, y in zip(power, case["power_demand"], strict=True)
    )
    assert isclose(case["block_hours"] * sum(hydrogen), 6)
