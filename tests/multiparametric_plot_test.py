"""Live results and plotting should survive model inspection and storage."""

import numpy as np
import pytest
from dill import load
from matplotlib import pyplot as plt

from energia import Model, Resource


def test_live_solution_and_saved_prices(tmp_path):
    model = Model()
    assert model.solution is None
    model.labor = Resource(take=True, price=(7.86, 8.89))
    model.labor.release == 2
    model.cash.spend.obj()
    model.solve()
    first = model.solution
    assert first is model.program.solutions[0]
    point = first.at(8.375)
    assert point.objective == pytest.approx(16.75)
    assert point[model.cash.spend.V()[0]] == pytest.approx(16.75)
    assert point.region.constraints
    assert point.region.equations
    plot = first.plot()
    assert not model.program.evaluation
    model.solve()
    assert model.solution is model.program.solutions[1]
    assert model.solution is not first
    assert model.eval(8.375, n_sol=0)[model.cash.spend.V()[0]] == pytest.approx(16.75)
    path = tmp_path / "prices.energia"
    model.save(path=path, n_sol=0)
    with path.open("rb") as file:
        recovered = load(file)
    assert recovered.at(8.375).objective == pytest.approx(16.75)
    assert recovered.evaluate_objective(np.array([[8.375]])) == pytest.approx(16.75)
    np.testing.assert_allclose(recovered.plot().data[0].values, plot.data[0].values)
    view = recovered.plot().render()
    try:
        assert view.axes[0].get_ylabel() == "Objective"
    finally:
        plt.close(view.figure)
