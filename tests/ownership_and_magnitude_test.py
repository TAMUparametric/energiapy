"""Exercise model ownership before keys merge and scalar limits after conversion."""

from datetime import date
from fractions import Fraction

import numpy as np
import pytest

from energia import Currency, ExchangeRates, Model, Process, Resource
from energia.modeling.parameters.conversion import Conversion
from energia.units import MW, convert, kW, validate_resource_basis

KEY = (date(2026, 1, 1), "base")


@pytest.mark.parametrize("foreign_first", [False, True])
def test_identically_named_inputs_cannot_change_a_local_yield(foreign_first):
    m, other = Model(), Model()
    m.hydrogen, m.water, other.water = Resource(), Resource(), Resource()
    left, right = (other.water, m.water) if foreign_first else (m.water, other.water)
    recipe = m.hydrogen - 9 * left - 3 * right
    with pytest.raises(ValueError):
        validate_resource_basis(m.water, m.hydrogen, conversion=recipe)
    assert recipe[left] == -9 and recipe[right] == -3
    local = m.hydrogen - 9 * m.water - 3 * m.water
    validate_resource_basis(m.water, m.hydrogen, conversion=local)
    assert local[m.water] == -12


def test_conversion_metadata_cannot_reference_another_model():
    m, other = Model(), Model()
    for model in (m, other):
        model.hydrogen, model.water = Resource(), Resource()
        model.pem = Process()
    terms = {m.water: -9, m.hydrogen: 1}
    for metadata in ({"operation": other.pem}, {"basis": other.hydrogen}):
        recipe = Conversion.from_balance(terms, **metadata)
        with pytest.raises(ValueError):
            validate_resource_basis(m.water, m.hydrogen, conversion=recipe)
    local = Conversion.from_balance(terms, operation=m.pem, basis=m.hydrogen)
    validate_resource_basis(m.water, m.hydrogen, conversion=local)


def test_duplicate_registration_leaves_rejected_currency_available():
    m = Model()
    m.usd, m.eur = Currency(), Currency()
    rejected = Currency()
    with pytest.raises(AttributeError, match="already defined"):
        m.usd = rejected
    assert rejected.model is None
    m.inr = rejected
    assert m.inr is rejected and m.inr.name == "inr"


@pytest.mark.parametrize("as_reference", [True, False])
def test_dated_quotes_require_registration_beyond_a_model_attribute(as_reference):
    m = Model()
    m.usd, m.eur = Currency(), Currency()
    detached = Currency()
    detached.name, detached.model = "eur", m
    reference, currency = (detached, m.usd) if as_reference else (m.usd, detached)
    with pytest.raises(ValueError):
        ExchangeRates(reference, [currency], [KEY], [(*KEY, currency, 0.8)])


@pytest.mark.parametrize(
    "invalid", [Fraction(1, 10**400), 10**400], ids=["small", "large"]
)
def test_quotes_must_be_representable_after_conversion_to_float(invalid):
    m = Model()
    m.usd, m.eur = Currency(), Currency()
    with pytest.raises(ValueError):
        ExchangeRates(m.usd, [m.eur], [KEY], [(*KEY, m.eur, invalid)])
    with pytest.raises(ValueError):
        m.eur.set_rate(m.usd, invalid)
    assert not m.eur.exchange and not m.usd.exchange


def test_extended_precision_must_fit_a_scalar_result():
    maximum = np.longdouble(np.finfo(float).max)
    with np.errstate(over="ignore"):
        with pytest.raises(ValueError, match="nonfinite"):
            convert(maximum, MW, kW)
    if np.finfo(np.longdouble).max > maximum:
        # An array can still represent the same physical result at its original precision.
        values = np.array([maximum])
        assert np.isfinite(convert(values, MW, kW)).all()
