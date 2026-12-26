"""Custom, model-local units retain their original basis and orientation."""

import math

import pytest

from energia import Unit
from energia.units import L, MW, MWh, convert, factor, g, h, kg, kW, kWh, m3, s, tonne


def test_derivation_order_and_direct_construction():
    gram = Unit(label="g")
    assert gram.howmany(gram) == 1
    for kilogram in (1000 * gram, Unit(basis=gram, times=1000)):
        tonne = Unit(basis=kilogram, times=1000)
        assert tonne.basis is gram
        assert gram / tonne == pytest.approx(1e-6)
        assert tonne / gram == pytest.approx(1e6)
        assert (kilogram / 2).howmany(gram) == pytest.approx(500)
        assert (kilogram / 2) / tonne == pytest.approx(0.0005)
    assert gram.basis is None
    assert gram.times == 1


@pytest.mark.parametrize("reverse", [False, True])
def test_derived_siblings_do_not_rebase_the_parent(reverse):
    mw = Unit(label="MW")
    first, second = (5, 1000) if reverse else (1000, 5)
    parts = {n: mw / n for n in (first, second)}
    assert parts[5].howmany(parts[1000]) == pytest.approx(200)
    assert parts[1000] / parts[5] == pytest.approx(0.005)
    assert mw.basis is None and mw.times == 1


def test_equal_labels_do_not_establish_a_shared_root():
    with pytest.raises(ValueError):
        Unit(label="kg") / Unit(label="kg")


@pytest.mark.parametrize("scale", [0, -1, math.inf, -math.inf, math.nan, False, True])
def test_invalid_scale_leaves_root_usable(scale):
    root = Unit(label="MW")
    for operation in (
        lambda: scale * root,
        lambda: root / scale,
        lambda: Unit(root, scale),
    ):
        with pytest.raises((TypeError, ValueError)):
            operation()
        assert root.basis is None and root.times == 1
    assert (root / 1000) / root == pytest.approx(0.001)


@pytest.mark.parametrize(
    "value,source,target,expected",
    [
        (0.2, MW, kW, 200),
        (1, g, tonne, 1e-6),
        (1, tonne, g, 1e6),
        (100, m3, L, 100000),
        (100, m3 / h, L / s, 100 / 3.6),
        (55, kWh / kg, MWh / tonne, 55),
        (50, kg / MWh, kg / kWh, 0.05),
    ],
)
def test_physical_conversions(value, source, target, expected):
    assert math.isclose(convert(value, source, target), expected, rel_tol=1e-9)
    assert value * factor(source, target) == pytest.approx(expected)
    assert convert(expected, target, source) == pytest.approx(value)


def test_temperatures_are_not_all_scales():
    from energia.units import K, convert, degC, delta_degC, factor

    assert convert(25, degC, K) == pytest.approx(298.15)
    assert convert(298.15, K, degC) == pytest.approx(25)
    assert convert(25 - 15, delta_degC, K) == pytest.approx(10)
    assert factor(delta_degC, K) == 1
    for src, dst in [(degC, K), (K, degC)]:
        with pytest.raises(ValueError):
            factor(src, dst)


def test_reject_unrepresentable_scales_and_rates():
    from energia.units import per_unit_factor

    root = Unit()
    small, large = 1e-200 * root, 1e200 * root
    for source, target in ((small, large), (large, small)):
        with pytest.raises(ValueError):
            factor(source, target)
    with pytest.raises(ValueError):
        per_unit_factor(small, root, numerator=1e200)
    with pytest.raises(ValueError):
        per_unit_factor(large, root, numerator=1e-200)
    assert per_unit_factor(root, large, numerator=0) == 0
