"""Check the multiparametric solution and both evaluated hydrogen requests."""

from math import isclose

from .application_notebooks import run_application


def test_hydrogen_evaluations_meet_requests_with_available_water(tmp_path, monkeypatch):
    case = run_application("parametric_hydrogen", tmp_path, monkeypatch)
    assert case["m"].program.solution.critical_regions
    result = case["result"]
    for _, row in result.iterrows():
        assert isclose(row["Delivered"], row["Hydrogen requested"], abs_tol=1e-4)
        assert row["Water used"] <= row["Water available"] + 1e-4
    assert result.iloc[0]["Wind generation"] < result.iloc[1]["Wind generation"]
