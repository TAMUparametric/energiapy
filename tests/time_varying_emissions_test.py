"""Paper-scale regressions against separately solved Energia 1.x notebooks."""

import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "docs/examples/case_studies/time_varying_emissions.py"
VALIDATION = ROOT / "docs/validation/time_varying_emissions"


@pytest.fixture(scope="module")
def study():
    return runpy.run_path(str(CASE))


@pytest.fixture(scope="module")
def historical():
    helpers = runpy.run_path(str(VALIDATION / "compare.py"))
    return helpers, helpers["read"](VALIDATION / "baseline.json.gz")["scenarios"]


@pytest.mark.parametrize(
    "variant,label",
    [
        ("constant", "cost"),
        ("hourly", "cost"),
        ("constant", "emissions"),
        ("hourly", "emissions"),
        ("constant", "manual_10"),
        ("constant", "manual_40"),
        ("hourly", "manual_40"),
        ("constant", "manual_80"),
        ("hourly", "sweep_100"),
    ],
)
def test_original_paper_scenarios(study, historical, variant, label):
    helpers, baseline = historical
    kwargs = {}
    if label == "emissions":
        kwargs["objective"] = "emissions"
    elif "_" in label:
        kwargs.update(
            reduction=int(label.split("_")[1]),
            baseline_gwp=baseline[f"{variant}/cost"]["emissions"],
            sweep=label.startswith("sweep_"),
        )
    actual = study["build"](variant, **kwargs).solve()
    expected = baseline[f"{variant}/{label}"]
    assert actual["status"] == expected["status"]
    if expected["status"] == "optimal":
        assert actual["objective"] == pytest.approx(
            expected["objective"], rel=1e-8, abs=1e-5
        )
        assert actual["objective"] == pytest.approx(
            actual["emissions" if label == "emissions" else "cost"], rel=1e-10, abs=1e-6
        )
        frame, spec = study["inputs"](variant)
        assert (
            helpers["residuals"](
                actual,
                spec,
                frame,
                variant,
                label,
                baseline[f"{variant}/cost"]["emissions"],
            )
            <= 1e-5
        )
        for field in ("production", "consumption", "discharge"):
            assert actual[field].keys() == expected[field].keys()
            assert all(len(values) == 24 for values in actual[field].values())


def test_original_comparator_differences(study):
    frame, constant = study["inputs"]("constant")
    _, hourly = study["inputs"]("hourly")
    assert len(frame) == 24
    assert constant["resources"]["GridPower"]["gwp"] == 353.83
    assert hourly["resources"]["GridPower"]["gwp"] == pytest.approx(frame["GWP"].max())
    assert constant["processes"]["PEM"]["prod_max"] == 18.75
    assert hourly["processes"]["PEM"]["prod_max"] == 0.001
    assert len(constant["processes"]) == 6
    assert len(hourly["processes"]) == 9
    # AWE's duplicate name is not silently repaired during the port.
    assert "AWE" not in hourly["processes"]
    assert hourly["processes"]["PEM"]["conversion"]["Power"] == -0.064
