"""Boundary cases for physical data and dated prices."""

from datetime import date

import numpy as np
import pytest

from energia import Currency, ExchangeRates, Model, Unit
from energia.units import K, MW, convert, degC, factor, kW


def test_invalid_custom_unit_definitions_fail_early():
    with pytest.raises(ValueError):
        Unit(times=1000)
    with pytest.raises(TypeError):
        Unit(basis="kg", times=1000)
    with pytest.raises(TypeError):
        Unit().howmany("kg")


def test_nonfinite_result_and_offsets_cannot_become_solver_scales():
    with np.errstate(over="ignore"):
        with pytest.raises(ValueError, match="nonfinite"):
            convert(np.finfo(float).max, MW, kW)
    for unit in (K, degC):
        with pytest.raises(ValueError):
            factor(degC, unit)


def test_labeled_metadata_and_explicit_units_must_not_compete():
    xr = pytest.importorskip("xarray")
    demand = xr.DataArray([1.0], dims="hour", attrs={"units": "kW"})
    with pytest.raises(ValueError, match="metadata"):
        convert(demand, MW, kW)


def test_dated_quotes_require_an_owned_reference_and_currency_endpoints():
    model = Model()
    model.usd, model.eur = Currency(), Currency()
    key = (date(2026, 1, 1), "base")
    quotes = [(*key, model.eur, 0.8)]
    with pytest.raises(ValueError):
        ExchangeRates(Currency(), [model.eur], [key], quotes)
    table = ExchangeRates(model.usd, [model.eur], [key], quotes)
    with pytest.raises(TypeError):
        table.factor(model.usd, "eur", on=key[0], scenario=key[1])


def test_rates_with_identical_currency_names_are_model_local():
    first, second = Model(), Model()
    for model, rate in [(first, 0.8), (second, 0.9)]:
        model.usd, model.eur = Currency(), Currency()
        model.eur.set_rate(model.usd, rate)
    assert first.eur.howmany(first.usd) == pytest.approx(0.8)
    assert second.eur.howmany(second.usd) == pytest.approx(0.9)
    with pytest.raises(ValueError):
        first.eur.howmany(second.usd)


def test_unregistered_currencies_have_no_exchange_path():
    first, second = Currency(), Currency()
    assert first.howmany(first) == 1
    assert not first.exchange
    with pytest.raises(ValueError):
        first.howmany(second)
    with pytest.raises(ValueError):
        first.set_rate(second, 1)
    assert not first.exchange and not second.exchange
