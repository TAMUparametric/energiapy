"""Keep resource-balance compilation compact without changing solver or parameter behavior."""

import pytest
from gana.backends.native.constraints import NativeConstraint

from energia import Currency, Model, Periods, Process, Resource


@pytest.mark.parametrize("hours", [1, 24, 240])
def test_resource_balances_preserve_compact_rows(hours):
    m = Model()
    m.hour = Periods()
    m.year = hours * m.hour
    m.fuel, m.power = Resource(), Resource()
    m.usd = Currency()
    m.fuel.consume(m.hour) <= 10
    m.power.release(m.hour) == [1] * hours
    m.generator = Process(m.power == -2 * m.fuel)
    m.generator.capacity(m.year) <= 2
    m.generator.operate(m.hour) <= 1
    m.generator.locate()
    m.usd.spend(m.fuel.consume, m.hour) == 3
    m.usd.spend.obj()

    if hours > 1:
        for resource in (m.fuel, m.power):
            constraint = getattr(m.program, f"{resource}_{m.network}_{m.hour}_grb")
            assert isinstance(constraint, NativeConstraint)
            assert "_legacy_cache" not in vars(constraint)
            assert len(constraint) == hours
    m.opt()
    assert m.program.active_objective.X == pytest.approx(6 * hours)
    assert m.fuel.consume(m.hour).output(aslist=True) == pytest.approx([2] * hours)


def test_bound_parameter_values_survive_compact_bookkeeping():
    m = Model()
    m.hour = Periods()
    m.day = 4 * m.hour
    m.fuel, m.power = Resource(), Resource()
    m.generator = Process(m.power == -m.fuel)
    m.generator.capacity(m.day) <= 12
    factors = [0.25, 0.5, 0.75, 1]
    sample = m.generator.operate(m.hour)
    sample.prep(norm=False) <= factors
    record = m.scenario[m.operate][m.generator][m.network][m.hour]["ub"]
    assert list(record._) == factors
    constraint = getattr(m.program, f"operate{sample.domain.idxname}_ub")
    assert isinstance(constraint, NativeConstraint)
    assert "_legacy_cache" not in vars(constraint)


def test_lower_bound_metadata_preserves_scalar_and_symbolic_shapes():
    m = Model()
    m.hour = Periods()
    m.day = 3 * m.hour
    m.fuel, m.power = Resource(), Resource()
    m.fuel.consume(m.hour) >= 3
    scalar = m.scenario[m.consume][m.fuel][m.network][m.hour]["lb"]
    assert list(scalar._) == [3]
    m.generator = Process(m.power == -m.fuel)
    m.generator.capacity(m.day) <= 12
    sample = m.generator.operate(m.hour)
    sample >= 0.3
    assert m.scenario[m.operate][m.generator][m.network][m.hour]["lb"] == 1.0
    constraint = getattr(m.program, f"operate{sample.domain.idxname}_lb")
    assert isinstance(constraint, NativeConstraint)
    assert "_legacy_cache" not in vars(constraint)
