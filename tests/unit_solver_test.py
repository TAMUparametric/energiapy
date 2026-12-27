"""Resolve physical scales before compiling solver rows."""

import operator

import pytest
from gana import Prg, V, inf, sigma
from highspy import HighsModelStatus

from energia import Currency, Location, Model, Periods, Process, Resource, Unit
from energia.units import K, MW, convert, degC, factor, kW


def test_minimum_mw_reported_in_kw():
    program = Prg()
    program.capacity = V()
    program.minimum = program.capacity >= 0.2
    program.goal = inf(factor(MW, kW) * program.capacity)
    program.opt(using="highs")
    assert program.formulation.getModelStatus() == HighsModelStatus.kOptimal
    assert program.obj() == pytest.approx(200)


def two_sites():
    model = Model()
    model.hour = Periods()
    model.north, model.south = Location(), Location()
    model.plant = Process()
    return model


def sparse_case(scale, reverse):
    model = two_sites()
    model.day = 5 * model.hour
    plant = model.plant
    north = plant.capacity(model.north, model.hour)
    south = plant.capacity(model.south, model.hour)
    north <= 10
    south <= 10
    selections = (
        plant.capacity(model.north, model.hour[1::2]),
        plant.capacity(model.south, model.hour[::2]),
    )
    before = sum(map(len, model.program.variable_sets))
    assert before == 10
    rows = []
    for sample, limits in zip(selections, ([200, 400], [100, 300, 500]), strict=True):
        expression = sample * scale if reverse else scale * sample
        assert expression.program is model.program
        constraint = expression >= limits
        assert len(constraint) == len(limits)
        for row, limit in zip(constraint._, limits, strict=True):
            assert row.leq
            assert row.B == -limit
            assert list(row.function.matrix.values()) == [-1000]
            rows.append((dict(row.function.matrix), row.B))
    total = north + south
    objective = scale * total if reverse else total * scale
    assert objective.program is model.program
    model.program.goal = inf(sigma(objective.F))
    model.opt()
    assert model.program.status == "optimal"
    assert sum(map(len, model.program.variable_sets)) == before
    assert sum(map(len, model.program.constraint_sets)) == 15
    assert model.program.obj() == pytest.approx(1500)
    assert north.output(aslist=True) == pytest.approx([0, 0.2, 0, 0.4, 0])
    assert south.output(aslist=True) == pytest.approx([0.1, 0, 0.3, 0, 0.5])
    selected = {
        (str(key[1]), str(key[-1])): value
        for sample in selections
        for key, value in sample.output(asdict=True).items()
    }
    assert selected == pytest.approx(
        {
            ("north", "hour[1]"): 0.2,
            ("north", "hour[3]"): 0.4,
            ("south", "hour[0]"): 0.1,
            ("south", "hour[2]"): 0.3,
            ("south", "hour[4]"): 0.5,
        }
    )
    return rows, selected


def test_sparse_unit_factors_match_manual_rows_and_solutions():
    control = sparse_case(1000, False)
    for reverse in (False, True):
        assert sparse_case(factor(MW, kW), reverse) == control


@pytest.mark.parametrize("relation", [operator.eq, operator.le, operator.ge])
def test_repeated_expression_names_across_operand_orders(relation):
    model = two_sites()
    north = model.plant.capacity(model.north, model.hour)
    south = model.plant.capacity(model.south, model.hour)
    north <= 10
    south <= 10
    relation(5 + north, 8)
    relation(south + 5, 9)
    assert sum(map(len, model.program.constraint_sets)) == 4
    (north + south).opt(maximize=relation is not operator.ge)
    assert model.program.status == "optimal"
    assert north.output(aslist=True) == pytest.approx([3])
    assert south.output(aslist=True) == pytest.approx([4])


@pytest.mark.parametrize("combined", [False, True])
@pytest.mark.parametrize(
    "operation",
    [
        lambda c: c * kW,
        lambda c: kW * c,
        lambda c: c * (3 * kW),
        lambda c: (3 * kW) * c,
        lambda c: c * Unit(),
        lambda c: c + degC,
        lambda c: (2 * kW) + c,
        lambda c: (2 * kW) - c,
        lambda c: c - (2 * kW),
        lambda c: c >= 2 * kW,
        lambda c: c == kW,
        lambda c: c <= [2 * kW],
        lambda c: convert(c, degC, K),
    ],
)
def test_invalid_coefficients_do_not_change_the_model(combined, operation):
    model = two_sites()
    sample = model.plant.capacity(model.north, model.hour)
    expr = sample + 1 if combined else sample
    before = len(model.program.variable_sets)
    with pytest.raises(TypeError, match="magnitude|unit"):
        operation(expr)
    assert len(model.program.variable_sets) == before
    assert not model.program.constraint_sets


def test_unit_bearing_prices_and_balances_are_rejected_before_binding():
    model = Model()
    model.usd = Currency()
    with pytest.raises(TypeError, match="unit"):
        model.power = Resource(take=True, price=2 / kW)
    assert not model.resources
    model.power = Resource()
    with pytest.raises(TypeError, match="unit"):
        model.usd.spend(model.power.consume) == 2 / kW
    with pytest.raises(TypeError, match="unit"):
        model.power.consume.prep(nominal=3 * kW)
    with pytest.raises(TypeError, match="unit"):
        _ = model.power * (55 * kW)
    with pytest.raises(TypeError, match="unit"):
        _ = (55 * kW) * model.power
    mix = -55 * model.power
    with pytest.raises(TypeError, match="unit"):
        _ = (2 * kW) * mix
    with pytest.raises(TypeError, match="unit"):
        mix[model.power] = [1, 2 * kW]
    assert mix[model.power] == -55
    assert not model.program.variable_sets
    assert not model.program.constraint_sets
