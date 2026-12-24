"""Declared objective values, certified bounds and deterministic result identity."""

import json
from pathlib import Path

import gana
import pytest

from energia import Currency, Model, Periods, Process, Resource

LEGACY = gana.__version__.startswith("1.")


def labor_model():
    model = Model("labor")
    model.labor = Resource(take=True, price=3)
    model.labor.release == 2
    return model


def generator(hours, minimum=1):
    model = Model()
    model.hour = Periods()
    model.year = hours * model.hour
    model.fuel, model.power = Resource(), Resource()
    model.usd = Currency()
    model.fuel.consume(model.hour) <= 10
    output = model.power.release(model.hour)
    if minimum == 1:
        output == [1] * hours
    else:
        output >= minimum
        output <= 1
    model.generator = Process(model.power == -2 * model.fuel)
    model.generator.capacity(model.year) <= 2
    model.generator.operate(model.hour) <= 1
    model.generator.locate()
    model.usd.spend(model.fuel.consume, model.hour) == 3
    return model


@pytest.mark.parametrize("using", ["highs", "gurobi"])
def test_selected_objectives_survive_redeclaration_and_export(
    using, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    m = labor_model()
    p = m.program
    m.cash.spend.obj()
    first = p.active_objective
    assert p.obj() is None
    if not LEGACY:
        assert first.X == {}
    m.opt(using=using)
    (2 * m.cash.spend(m.horizon)).opt(maximize=True, using=using)
    assert p.obj(n_sol=0) == 6
    assert p.obj() == p.obj(n_sol=1) == 12
    if not LEGACY:
        assert first.X == {0: 6}
        assert p.active_objective.X == {1: 12}

    for number, expected in enumerate(
        [("min", 6), ("min", -12) if LEGACY else ("max", 12)]
    ):
        path = tmp_path / f"{number}.json"
        m.save(as_type="json", path=path, n_sol=number)
        result = json.loads(path.read_text())
        assert (result["objective_sense"], result["objective_value"]) == expected
        assert result["format_version"] == (1 if LEGACY else 2)
        if not LEGACY:
            assert result["coordinate_fingerprint"].startswith("sha256:")

    # A negative maximum represents a loss even though the solver minimizes a positive cost.
    (m.cash.spend(m.horizon) - 9).opt(maximize=True, using=using)
    assert p.obj() == -3
    assert p.obj(n_sol=1) == 12


@pytest.mark.parametrize("minimum, expected", [(1, (6, 6)), (0.5, (3, 6))])
def test_spending_bounds_preserve_prior_fuel_minimum(minimum, expected):
    m = generator(1, minimum)
    m.fuel.consume(m.hour).opt()
    spending = m.usd.spend(m.fuel.consume, m.hour)
    assert spending.bounds() == expected
    assert m.program.obj(n_sol=0) == 2 * minimum
    assert (m.program.obj(n_sol=1), m.program.obj(n_sol=2)) == expected
    assert m.program.status == "optimal"


def test_infeasible_bound_keeps_prior_solution():
    m = labor_model()
    m.cash.spend.opt()
    p = m.program
    prior = p.solution
    p.impossible = p.spend[0] <= -1
    with pytest.raises(RuntimeError, match="infeasible"):
        m.cash.spend.bounds()
    assert p.status == "infeasible"
    assert p.n_solutions == 1
    assert p.solution is prior
    assert p.obj() == p.obj(n_sol=0) == 6


def test_unbounded_maximum_does_not_repeat_the_minimum():
    m = Model()
    m.labor = Resource(take=True, price=3)
    m.labor.release >= 2
    with pytest.raises(RuntimeError, match="unbounded"):
        m.cash.spend.bounds()
    assert m.program.status == "unbounded"
    assert m.program.n_solutions == 1
    assert m.program.obj() == 6


def test_hourly_balance_rows_survive_family_growth():
    m = generator(3)
    for resource in (m.fuel, m.power):
        assert len(getattr(m.program, f"{resource}_{m.network}_{m.hour}_grb")) == 3
    m.usd.spend.opt()
    assert m.program.obj() == 18
    assert m.fuel.consume(m.hour).output(aslist=True) == [2, 2, 2]
    if not LEGACY:
        assert not m.program.overwrite


def test_import_gana_1_9_labor_maximum():
    """The original Gana 1.9 HiGHS file records the negated cost, −6."""
    m = labor_model()
    m.cash.spend.obj(maximize=True)
    path = Path(__file__).parent / "fixtures" / "labor-max-v1.json"
    m.program.import_solution(path)
    assert m.program.obj() == 6
    assert m.program.n_formulations == 0
    assert m.program.solution.asdict()["spend"] == [6, 6]


def test_import_preserves_decision_order(tmp_path):
    def supply(first, second):
        m = Model()
        for resource in (first, second):
            setattr(m, resource, Resource(take=True, price=3))
            getattr(m, resource).release == 2
        m.cash.spend.obj()
        return m

    original = supply("coal", "gas")
    original.opt()
    path = tmp_path / "supply.json"
    original.save(as_type="json", path=path)
    matching = supply("coal", "gas")
    matching.program.import_solution(path)
    assert matching.program.n_formulations == 0
    assert matching.program.obj() == 12
    assert matching.program.solution.asdict() == original.program.solution.asdict()

    # Version 1 stores positional columns and cannot identify a permutation.
    if not LEGACY:
        swapped = supply("gas", "coal")
        assert swapped.program.A == original.program.A
        assert swapped.program.B == original.program.B
        assert swapped.program.C == original.program.C
        with pytest.raises(ValueError, match="coordinates"):
            swapped.program.import_solution(path)
        assert swapped.program.n_solutions == 0
        assert swapped.program.obj() is None


@pytest.mark.parametrize("attempt", ["incumbent", "stale"])
def test_bound_requires_both_a_new_solution_and_proof_of_optimality(
    attempt, monkeypatch
):
    m = labor_model()
    sample = m.cash.spend
    sample.opt()
    solve = sample.opt

    def uncertified(*, maximize):
        if attempt == "incumbent":
            solve(maximize=maximize)
            m.program.status = "incumbent"
        # A no-op leaves the preceding solve's optimal status intact.

    monkeypatch.setattr(sample, "opt", uncertified)
    with pytest.raises(RuntimeError, match="Cannot certify bound"):
        sample.bounds()
    assert m.program.n_solutions == (2 if attempt == "incumbent" else 1)
    assert m.program.obj(n_sol=0) == 6
