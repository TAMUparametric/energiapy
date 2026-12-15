"""Check hydrogen service, residual emissions and the sequestration credit."""

from math import isclose

from .application_notebooks import run_application


def test_pathway_portfolios_serve_demand_and_value_sequestration(tmp_path, monkeypatch):
    case = run_application("hydrogen_pathways", tmp_path, monkeypatch)
    for model in case["plans"].values():
        served = model.hydrogen.release(model.year).output(aslist=True)
        assert isclose(sum(served), sum(case["demand"]), abs_tol=1e-6)

    results = case["results"]
    assert results.loc["Green only", "Vented CO₂ (tonnes)"] == 0
    assert results.loc["Blue only", "Vented CO₂ (tonnes)"] > 0
    assert (
        results.loc["Portfolio with credit", "Planning cost"]
        <= results.loc["Portfolio without credit", "Planning cost"] + 1e-6
    )
