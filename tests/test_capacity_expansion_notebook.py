"""Check annual investment and retirement under the two planning horizons."""

from math import isclose

import numpy as np

from .application_notebooks import run_application


def test_stock_carries_over_and_only_additions_incur_investment(tmp_path, monkeypatch):
    """Declining prices favor waiting. In year three retiring two saves 20 and costs 2."""
    case = run_application("capacity_expansion", tmp_path, monkeypatch)
    full = case["full"]
    separate = np.array(case["myopic_rows"])
    expected = [[4, 2, 0, 4], [7, 3, 0, 7], [5, 0, 2, 5]]
    for schedule in (full, separate):
        np.testing.assert_allclose(schedule, expected, rtol=1e-7, atol=1e-6)
        assert np.allclose(schedule[:, 3], [4, 7, 5])
        opening = 2
        for installed, added, retired, served in schedule:
            assert isclose(installed, opening + added - retired, abs_tol=1e-7)
            assert retired <= opening + 1e-7
            assert served <= installed + 1e-7
            opening = installed

    annual = [248, 324 / 1.05, 62 / 1.05**2]
    for cost, reference in zip(case["myopic_costs"], annual, strict=True):
        assert isclose(cost, reference, abs_tol=1e-6)
    assert isclose(case["full_cost"], sum(annual), abs_tol=1e-6)
    assert case["full_cost"] <= case["myopic_cost"] + 1e-6
    assert isclose(case["full_cost"], case["myopic_cost"], abs_tol=1e-6)
