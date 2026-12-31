"""Conversion must not declare a family or infer a domain."""

import pytest

from energia import Location, Model, Periods, Process


def state(sample):
    program = sample.program
    return (
        program.n_variables,
        program.n_constraints,
        tuple(map(len, program.variable_sets)),
        str(sample.domain),
        program.n_solutions,
    )


def test_conversion():
    model = Model()
    model.north, model.south = Location(), Location()
    model.hour, model.plant = Periods(), Process()
    sample = model.plant.capacity(model.north, model.hour)
    for missing in (sample, model.plant.capacity()):
        before = state(missing)
        with pytest.raises(ValueError, match="bound"):
            missing.__gana__()
        assert state(missing) == before
    sample == 3
    before = state(sample)
    assert sample.__gana__()[0] is model.program.capacity[0]
    for expression in (sample * 200, 200 * sample):
        assert expression.__gana__() is expression.F
    assert state(sample) == before
    _ = expression <= 600
    assert model.program.n_constraints == before[1] + 1
    expression.opt()
    assert model.program.obj() == pytest.approx(600)


def test_projection():
    model = Model()
    model.hour = Periods()
    model.north, model.south = Location(), Location()
    model.plant = Process()
    model.day = 5 * model.hour
    for site in (model.north, model.south):
        model.plant.capacity(site, model.hour) <= 10
    for site, offset in ((model.north, 0), (model.south, 5)):
        sample = model.plant.capacity(site, model.hour[1::2])
        before = state(sample)
        selected = sample.__gana__()
        assert state(sample) == before
        assert len(selected) == 2
        assert selected[0] is model.program.capacity[offset + 1]
        assert selected[1] is model.program.capacity[offset + 3]


def test_unknown_site_in_bound_family():
    model = Model()
    model.north, model.south = Location(), Location()
    model.hour, model.plant = Periods(), Process()
    model.plant.capacity(model.north, model.hour) <= 5
    missing = model.plant.capacity(model.south, model.hour)
    before = state(missing)
    with pytest.raises(ValueError, match="bound"):
        missing.__gana__()
    assert state(missing) == before
