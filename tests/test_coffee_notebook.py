"""Daily orders and the material yield through all five coffee processes."""

from math import isclose

from .application_notebooks import run_application


def test_coffee_deliveries_and_cherry_requirements(tmp_path, monkeypatch):
    """Only the ground fraction of the roast reaches brewing, which adds water."""
    case = run_application("coffee", tmp_path, monkeypatch)
    coffee, cherries, demand = case["coffee"], case["cherries"], case["demand"]
    assert all(isclose(actual, required) for actual, required in zip(coffee, demand, strict=True))
    assert isclose(sum(cherries) * 0.72, sum(demand))
