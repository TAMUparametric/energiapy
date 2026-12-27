"""Check the generated constraints as well as the values returned by HiGHS."""

import operator

import pytest

from energia import Location, Model, Periods, Process


def capacity(periods=1):
    model = Model()
    model.north, model.hour, model.plant = Location(), Periods(), Process()
    if periods > 1:
        model.year = periods * model.hour
    return model, model.plant.capacity(model.north, model.hour)


@pytest.mark.parametrize(
    "expression, rhs",
    [
        (lambda c: 5 + c, 8),
        (lambda c: c + 5, 8),
        (lambda c: 5 + c * 200, 605),
        (lambda c: 200 * c + 5, 605),
    ],
)
def test_capacity_equality_survives_operand_order(expression, rhs):
    model, c = capacity()
    c <= 10
    before = len(model.program.constraint_sets)
    _ = expression(c) == rhs
    assert len(model.program.constraint_sets) == before + 1
    c.opt(maximize=True)
    assert model.program.status == "optimal"
    assert c.output(aslist=True) == pytest.approx([3])
    assert model.program.obj() == pytest.approx(3)


@pytest.mark.parametrize(
    "expression, expected",
    [
        (lambda c: c * 200, 600),
        (lambda c: 200 * c, 600),
        (lambda c: c + 5, 8),
        (lambda c: 5 + c, 8),
        (lambda c: 5 + (200 * c), 605),
        (lambda c: 200 * c + 5, 605),
        (lambda c: (c + 5) * 200, 1600),
        (lambda c: 200 * (c + 5), 1600),
        (lambda c: -0.5 * c, -1.5),
        (lambda c: c * -0.5, -1.5),
        (lambda c: -0.5 * (c + 5), -4),
        (lambda c: (c + 5) * -0.5, -4),
        (lambda c: -0.5 + c, 2.5),
        (lambda c: c + -0.5, 2.5),
        (lambda c: -0.5 + (c + 5), 7.5),
        (lambda c: (c + 5) + -0.5, 7.5),
        (lambda c: sum([c], 5), 8),
        (lambda c: sum([c, 2 * c], 5), 14),
    ],
)
def test_scalar_objective(expression, expected):
    model, c = capacity()
    c == 3
    expression(c).opt()
    assert model.program.obj() == pytest.approx(expected)


def test_sum_identity_and_unsupported_left_operands():
    model, c = capacity()
    for expression in (c, 2 * c):
        assert sum([expression]) is expression
        assert 0.0 + expression is expression
        for left in (None, object(), []):
            with pytest.raises(TypeError):
                _ = left + expression
    assert not model.program.constraint_sets


ZERO_PRODUCTS = [
    lambda c: 0 * c,
    lambda c: c * 0,
    lambda c: 0 * (c + 5),
    lambda c: (c + 5) * 0,
]


@pytest.mark.parametrize("zero", ZERO_PRODUCTS)
@pytest.mark.parametrize("offset", [0, 5])
def test_zero_scale_retains_an_objective(zero, offset):
    model, c = capacity()
    c == 3
    product = zero(c)
    (product + offset if offset else product).opt()
    assert model.program.obj() == pytest.approx(offset)


@pytest.mark.parametrize("zero", ZERO_PRODUCTS)
@pytest.mark.parametrize(
    "rhs, status", [([0, 0, 0], "optimal"), ([0, 0, 1], "infeasible")]
)
def test_zero_scale_retains_every_row(zero, rhs, status):
    model, c = capacity(3)
    c <= 10
    before = len(model.program.constraint_sets)
    equality = zero(c) == rhs
    assert len(model.program.constraint_sets) == before + 1
    assert len(equality) == 3
    c.opt(maximize=True)
    assert model.program.status == status
    if status == "optimal":
        assert c.output(aslist=True) == pytest.approx([10, 10, 10])


@pytest.mark.parametrize("relation", [operator.eq, operator.le, operator.ge])
@pytest.mark.parametrize(
    "transform, expected", [(lambda c: c + 5, [3, 4]), (lambda c: 2 * c, [4, 4.5])]
)
def test_same_expression_name_at_distinct_locations(relation, transform, expected):
    model, north = capacity()
    model.south = Location()
    south = model.plant.capacity(model.south, model.hour)
    north <= 10
    south <= 10
    before = len(model.program.constraint_sets)
    relation(transform(north), 8)
    relation(transform(south), 9)
    assert len(model.program.constraint_sets) == before + 2
    (north + south).opt(maximize=relation is not operator.ge)
    assert north.output(aslist=True) == pytest.approx(expected[:1])
    assert south.output(aslist=True) == pytest.approx(expected[1:])
    assert model.program.obj() == pytest.approx(sum(expected))
