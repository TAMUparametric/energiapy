"""Conversion examples use the public physical vocabulary, not display names."""

import math
import subprocess
import sys

import numpy as np
import pytest

from energia import Model, misc_units, si_units


def test_importing_model_does_not_build_a_unit_registry():
    subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys, energia; assert 'energia.units' not in sys.modules",
        ],
        check=True,
    )


def test_explicit_unit_names_and_compound_quantities():
    from energia.units import L, convert, factor, h, kg, kW, kWh, m, m3, s, short_ton

    assert factor(m3, m**3) == pytest.approx(1)
    assert factor(kWh / h, kW) == pytest.approx(1)
    assert convert(1, short_ton, kg) == pytest.approx(907.18474)
    assert (100 * m3 / h).to(L / s).magnitude == pytest.approx(100 / 3.6)


def test_model_and_physical_rates_agree():
    from energia.units import MWh, kWh, per_unit_factor

    model = Model(init=[si_units, misc_units])
    assert model.kWh.howmany(model.J) == pytest.approx(3_600_000)
    assert model.MWh / model.kWh == pytest.approx(1000)
    assert model.mile / model.km == pytest.approx(1.609344)
    assert model.ton / model.kg == pytest.approx(1000)
    assert 50 * per_unit_factor(MWh, kWh) == pytest.approx(0.05)
    assert 50 * per_unit_factor(model.MWh, model.kWh) == pytest.approx(0.05)
    assert 50 * per_unit_factor(MWh, kWh, numerator=0.8) == pytest.approx(0.04)
    assert 0.4 * per_unit_factor(kWh, MWh) == pytest.approx(400)
    with pytest.raises(ValueError):
        per_unit_factor(kWh, MWh, numerator=math.nan)


def test_no_implicit_context_or_unverified_registries():
    import pint
    from energia.units import kg, kW, kWh, m3, factor, convert

    for src, dst in [(kg, m3), (kW, kWh)]:
        with pytest.raises(ValueError):
            convert(1, src, dst)
    with pytest.raises((TypeError, ValueError)):
        factor(pint.UnitRegistry().kg, kg)
    with pytest.raises(TypeError):
        convert(1, "ton", kg)
    with pytest.raises(TypeError):
        convert(1 * kg, kg, kg)
    with pytest.raises((TypeError, ValueError)):
        convert(np.array([1, np.inf]), kg, kg)
