"""Converting a bound sample must leave domain indices unchanged."""

import pytest

from energia import Linkage, Location, Model, Periods, Process, Transport


def test_no_index_cache_on_original_domain():
    m = Model()
    m.north, m.south = Location(), Location()
    m.hour, m.plant = Periods(), Process()
    _ = m.plant.capacity(m.north, m.hour) <= 1
    for site in (m.south, m.north):
        sample = m.plant.capacity(site, m.hour)
        before = vars(sample.domain).copy()
        if site is m.south:
            with pytest.raises(ValueError, match="bound"):
                sample.__gana__()
        else:
            assert sample.__gana__()[0] is m.program.capacity[0]
        assert vars(sample.domain) == before


def test_selection_on_explicit_linkage():
    m = Model()
    m.north, m.south = Location(), Location()
    m.hour, m.truck = Periods(), Transport()
    m.route = Linkage(source=m.north, sink=m.south)
    _ = m.truck.capacity(m.route, m.hour) <= 1
    sample = m.truck.capacity(m.route, m.hour)
    before = m.program.n_variables, m.program.n_constraints
    assert sample.__gana__()[0] is m.program.capacity[0]
    assert before == (m.program.n_variables, m.program.n_constraints)
