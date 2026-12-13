"""Check that selected periods constrain the existing variables in time order."""

import pytest

from energia import Location, Model, Periods, Process, Resource, Storage


@pytest.mark.parametrize("divide", [False, True])
@pytest.mark.parametrize("selection_first", [False, True])
def test_first_hour_binds_only_the_first_dispatch(divide, selection_first):
    m = Model()
    if divide:
        m.day = Periods()
        m.hours = m.day / 3
    else:
        m.hours = Periods()
        m.day = 3 * m.hours
    m.thermal = Process()
    m.thermal.capacity(m.day) == 8
    dispatch = m.thermal.operate(m.hours)
    first = m.thermal.operate(m.hours[0])
    if selection_first:
        first == 1
        dispatch <= 1
    else:
        dispatch <= 1
        first == 1

    dispatch.opt()
    assert dispatch.output(aslist=True) == pytest.approx([8, 0, 0])
    assert first.V()[0] is dispatch.V()[0]
    assert [domain.periods for domain in m.operate.domains] == [m.hours]


def test_terminal_inventory_leaves_earlier_periods_free():
    m = Model()
    m.hours = Periods()
    m.day = 3 * m.hours
    m.power = Resource()
    m.power.consume(m.hours) <= 20
    m.power.release(m.hours) == [8, 8, 8]
    m.battery = Storage(m.power == 0.9)
    for process in (m.battery.charge, m.battery.discharge):
        process.capacity(m.day) == 8
        process.operate(m.hours) <= 1
    m.battery.capacity(m.day) == 8
    inventory = m.battery.inventory(m.hours)
    inventory <= 1
    m.battery.inventory(m.hours[-1]) == 0

    m.battery.locate()
    inventory.opt(maximize=True)
    assert inventory.output(aslist=True) == pytest.approx([8, 8, 0])


def test_slice_crossing_days_uses_each_days_capacity():
    m = Model()
    m.week = Periods()
    m.days = m.week / 2
    m.hours = m.days / 3
    m.solar = Process()
    m.solar.capacity(m.days) == [4, 8]
    dispatch = m.solar.operate(m.hours)
    dispatch <= 1
    window = m.solar.operate(m.hours[2:5])
    window <= [0.5, 0.25, 0.75]

    dispatch.opt(maximize=True)
    assert dispatch.output(aslist=True) == pytest.approx([4, 4, 2, 2, 6, 8])
    assert window.output(aslist=True) == pytest.approx([2, 2, 6])
    assert list(window.output(asdict=True).values()) == pytest.approx([2, 2, 6])


def test_nested_slice_preserves_order_and_location_without_capacity():
    m = Model()
    m.hours = Periods()
    m.day = 5 * m.hours
    m.east, m.west = Location(), Location()
    m.thermal = Process()
    east = m.thermal.operate(m.east, m.hours)
    west = m.thermal.operate(m.west, m.hours)
    east <= 10
    west == 0
    m.thermal.operate(m.east, m.hours[::-1][1::2]) >= [2, 3]

    east.opt()
    assert east.output(aslist=True) == pytest.approx([0, 3, 0, 2, 0])
    assert west.output(aslist=True) == pytest.approx([0] * 5)


def test_invalid_hour_leaves_the_registry_untouched():
    m = Model()
    m.hours = Periods()
    m.day = 3 * m.hours
    m.thermal = Process()

    with pytest.raises(IndexError):
        m.thermal.operate(m.hours[3]) == 1
    with pytest.raises(ValueError, match="empty"):
        m.thermal.operate(m.hours[:0]) <= 1
    assert not m.operate.domains


def test_selected_bound_keeps_the_default_limit_for_other_hours():
    m = Model()
    m.hours = Periods()
    m.day = 3 * m.hours
    m.thermal = Process()
    m.thermal.capacity(m.day) == 8
    m.thermal.operate(m.hours[0]) == 0.5
    m.thermal.locate()

    dispatch = m.thermal.operate(m.hours)
    dispatch.opt(maximize=True)
    assert dispatch.output(aslist=True) == pytest.approx([4, 8, 8])


def test_zero_lower_bound_and_strided_selection_across_days():
    m = Model()
    m.hours = Periods()
    m.day = 3 * m.hours
    m.week = 2 * m.day
    m.thermal = Process()
    hours = m.hours[1::2]
    m.thermal.operate(hours) >= 0
    m.thermal.operate(hours) <= 3
    dispatch = m.thermal.operate(m.hours)
    dispatch <= 8

    dispatch.opt(maximize=True)
    assert dispatch.output(aslist=True) == pytest.approx([8, 3, 8, 3, 8, 3])
    assert m.scenario[m.operate][m.thermal][m.network][hours]["ub"] == 3


@pytest.mark.parametrize("values", [[1, 2], [1, 2, 3, 4]])
def test_profile_length_checked_before_binding_any_day(values):
    m = Model()
    m.hours = Periods()
    m.day = 3 * m.hours
    m.week = 2 * m.day
    m.thermal = Process()

    with pytest.raises(ValueError, match="Expected 3 values"):
        m.thermal.operate(m.hours[2:5]) == values
    assert not m.operate.domains


def test_reversed_profile_uses_matching_hourly_capacity():
    m = Model()
    m.hours = Periods()
    m.day = 3 * m.hours
    m.week = 2 * m.day
    m.thermal = Process()
    m.thermal.capacity(m.hours) == [2, 4, 6, 8, 10, 12]
    dispatch = m.thermal.operate(m.hours)
    dispatch <= 1
    window = m.thermal.operate(m.hours[::-2])
    window == [0.5, 1, 0.25]

    dispatch.opt()
    assert dispatch.output(aslist=True) == pytest.approx([0, 1, 0, 8, 0, 6])
    assert window.output(aslist=True) == pytest.approx([6, 8, 1])
