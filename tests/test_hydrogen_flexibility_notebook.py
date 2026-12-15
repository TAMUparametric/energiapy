"""Check the shortage account and the common emissions cap for all penalties."""

from math import isclose

from .application_notebooks import run_application


def test_shortages_fall_as_the_penalty_increases(tmp_path, monkeypatch):
    case = run_application("hydrogen_flexibility", tmp_path, monkeypatch)
    for model in case["plans"].values():
        served = sum(model.hydrogen.release(model.block).output(aslist=True))
        unmet = sum(model.program.shortage.output(aslist=True))
        assert isclose(served + unmet, sum(case["demand"]), abs_tol=1e-6)

    results = case["results"]
    assert results["Unmet hydrogen"].is_monotonic_decreasing
    assert results["Unmet hydrogen"].iloc[-1] < results["Unmet hydrogen"].iloc[0]
    assert results["CO₂"].max() <= case["emissions_cap"] + 1e-6
