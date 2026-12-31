"""Exercise the notebook's annual design and import on one day of mobility data."""

import json
from math import fsum
from pathlib import Path

import pytest


def mobility_example(monkeypatch):
    """Load the example through the model definition, before the annual solves."""
    examples = Path(__file__).resolve().parents[1] / "docs/examples/case_studies"
    monkeypatch.chdir(examples)
    path = examples / "materials_mobility_nexus.ipynb"
    namespace = {"__name__": "__main__"}
    for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        if cell["cell_type"] == "code":
            source = "".join(cell["source"])
            exec(compile(source, f"{path.name}#{cell['id']}", "exec"), namespace)
            if "Nexus" in namespace:
                return namespace
    pytest.fail("Missing Nexus model definition")


@pytest.fixture
def mobility_day(monkeypatch):
    example = mobility_example(monkeypatch)
    spec = example["SPEC"]["variants"]["mobility"]
    hourly_miles = spec["annual_demand"] / example["HOURS"]
    example["HOURS"] = 24
    example["PROFILES"] = example["PROFILES"].iloc[:24]
    spec["annual_demand"] = 24 * hourly_miles

    return example, example["build"]("mobility"), hourly_miles


def test_mobility_design_imports_with_original_demand_and_cost(mobility_day):
    _, study, hourly_miles = mobility_day
    spec = study.spec
    result = study.solve()

    # The original first-day optimum, with the same annual capacity charges.
    assert result["cost"] == pytest.approx(16_410_992_641.202374, rel=1e-8)
    assert result["emissions"] == pytest.approx(3_793_865_926.1542807, rel=1e-8)
    assert result["releases"]["Miles"] == pytest.approx([hourly_miles] * 24, abs=1e-5)
    assert result["design"]["Driving1"][0] == pytest.approx(
        max(result["operation"]["Driving1/G"]),
    )
    components = (
        -capacity * coefficients.get("Dummy", 0)
        for name, data in spec["processes"].items()
        for capacity, coefficients in zip(
            result["design"][name],
            data["materials"].values(),
            strict=True,
        )
    )
    residual = fsum([result["materials"]["Dummy"][0], *components])
    assert residual == pytest.approx(0, abs=1e-7)


def test_unworkable_proposal_restores_all_bounds(mobility_day, tmp_path, monkeypatch):
    example, study, _ = mobility_day
    program = study.model.program
    program.emission_limit = study.emissions >= 0
    program.objective = example["inf"](study.cost)
    solver = example["relaxation"](program, tmp_path)
    before = solver.getLp()
    propose = example["free_capacity_proposal"]

    def no_driving(study, name, data, columns, relaxed):
        proposal = propose(study, name, data, columns, relaxed)
        if name in ("Driving1", "Driving2"):
            return proposal[0], 0
        return proposal

    monkeypatch.setitem(example, "free_capacity_proposal", no_driving)
    example["integer_solution"](study, solver)
    after = solver.getLp()
    assert not solver.getOptionValue("solve_relaxation")[1]
    assert after.col_lower_ == before.col_lower_
    assert after.col_upper_ == before.col_upper_
    assert solver.getObjectiveValue() == pytest.approx(16_410_992_641.202374, rel=1e-7)
