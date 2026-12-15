"""Verify capacity-based land, employment, carbon and currency accounting."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_sustainable_design_indicators_and_policy(tmp_path, monkeypatch):
    """The two tight indicators fix the wind share while land has one hectare spare."""
    case = run_application("sustainable_design", tmp_path, monkeypatch)
    for i, model in enumerate((case["base"], case["policy"])):
        solar, wind = case["solar"][i], case["wind"][i]
        land, jobs, carbon = case["land"][i], case["jobs"][i], case["carbon"][i]
        assert isclose(solar + wind, 10, abs_tol=1e-7)
        assert np.allclose(
            [land, jobs, carbon],
            [2 * solar + 0.5 * wind, 0.2 * solar + 0.5 * wind, 2 * solar + 5 * wind],
        )
        objective = model.program.active_objective.X
        assert isclose(objective, 100 * solar + 132 * wind, abs_tol=1e-6)
        assert isclose(
            model.budget.spend.output(aslist=True)[0], objective, abs_tol=1e-6
        )
        assert isclose(model.land.dispose.output(aslist=True)[0], land, abs_tol=1e-7)
        assert isclose(model.service.release.output(aslist=True)[0], 10, abs_tol=1e-7)

    assert case["land"][1] <= 16 + 1e-7
    assert case["jobs"][1] >= 3 - 1e-7
    assert case["carbon"][1] <= 30 + 1e-7
    assert (
        case["policy"].program.active_objective.X
        > case["base"].program.active_objective.X
    )
    assert isclose(case["wind"][0], 0, abs_tol=1e-7)
    assert isclose(case["wind"][1], 10 / 3, abs_tol=1e-7)
    assert isclose(16 - case["land"][1], 1, abs_tol=1e-7)
