"""Check the two design objectives and the intermediate embodied emissions cap."""

from math import isclose

from .application_notebooks import run_application


def test_material_designs_meet_demand_and_respect_the_budget(tmp_path, monkeypatch):
    case = run_application("materials_and_emissions", tmp_path, monkeypatch)
    least_cost = case["least_cost"]
    least_carbon = case["least_carbon"]
    capped = case["capped"]
    for model, expected in (
        (case["economical"], least_cost["Cost"]),
        (case["cleanest"], least_carbon["Embodied emissions"]),
        (case["limited"], capped["Cost"]),
    ):
        served = model.power.release(model.block).output(aslist=True)
        assert isclose(sum(served), sum(case["demand"]), abs_tol=1e-6)
        assert isclose(expected, model.program.active_objective.X, rel_tol=1e-6)

    assert least_carbon["Embodied emissions"] < least_cost["Embodied emissions"]
    assert capped["Embodied emissions"] <= case["cap"] + 1e-6
    assert capped["Cost"] >= least_cost["Cost"] - 1e-6
