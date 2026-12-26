"""Static currency declarations form a consistent system of positive scales."""

import itertools
import math

import dill
import pytest

from energia import Currency, Model, Resource
from energia.modeling.parameters.conversion import Conversion


@pytest.fixture
def model():
    model = Model()
    model.usd, model.eur, model.inr, model.gbp = (Currency() for _ in range(4))
    return model


def snapshot(model):
    return [dict(c.exchange) for c in model.currencies]


@pytest.mark.parametrize("reverse", [False, True])
def test_rate_system_is_independent_of_entry_order(model, reverse):
    usd, eur, inr, gbp = model.currencies
    pairs = [(eur, 0.8 * usd), (inr, usd / 80)]
    for source, term in reversed(pairs) if reverse else pairs:
        assert source == term
    assert inr.howmany(eur) == pytest.approx(0.015625)
    assert eur.howmany(inr) * inr.howmany(eur) == pytest.approx(1)
    scales = {usd: 1, eur: 0.8, inr: 0.0125}
    for a, b, c in itertools.product(scales, repeat=3):
        assert a.howmany(b) == pytest.approx(scales[a] / scales[b])
        assert a.howmany(b) * b.howmany(c) == pytest.approx(a.howmany(c))
    before = snapshot(model)
    assert (usd == eur) is False
    assert usd != eur and usd == usd and inr in model.currencies
    assert gbp not in [usd, eur, inr]
    assert snapshot(model) == before
    for a, b in ((gbp, usd), (usd, gbp)):
        with pytest.raises(ValueError):
            a.howmany(b)


def test_group_join_consistency_and_read_only_mapping(model):
    usd, eur, inr, gbp = model.currencies
    eur.set_rate(usd, 0.8)
    gbp.set_rate(inr, 100)
    inr.set_rate(usd, 0.0125)
    assert gbp.howmany(eur) == pytest.approx(1.5625)
    assert eur.exchange[gbp] == pytest.approx(0.64)
    before = snapshot(model)
    usd.set_rate(eur, 1.25)
    gbp.set_rate(eur, 1.5625 * (1 + 1e-13))
    eur.set_rate(eur, 1)
    with pytest.raises(TypeError):
        eur.exchange[gbp] = 2
    assert snapshot(model) == before
    for a, b, value in [
        (usd, eur, 1),
        (gbp, eur, 1.5625 * (1 + 2e-12)),
        (usd, usd, 1.1),
    ]:
        with pytest.raises(ValueError):
            a.set_rate(b, value)
        assert snapshot(model) == before


@pytest.mark.parametrize(
    "bad", [True, False, 0, -1, math.nan, math.inf, -math.inf, [1], "1"]
)
def test_bad_quote_is_atomic(model, bad):
    usd, eur, inr, gbp = model.currencies
    eur.set_rate(usd, 0.8)
    before = snapshot(model)
    with pytest.raises((ValueError, TypeError)):
        inr.set_rate(usd, bad)
    with pytest.raises((ValueError, TypeError)):
        _ = inr == usd * bad
    assert snapshot(model) == before


def test_reject_cross_model_and_malformed_declarations(model):
    foreign = Model()
    foreign.usd = Currency()
    model.water = Resource()
    usd, eur, inr, gbp = model.currencies
    _ = eur == 0.8 * usd
    before = snapshot(model)
    for term in (2 * foreign.usd, usd + 2 * eur, Conversion(), 2 * model.water):
        with pytest.raises((TypeError, ValueError)):
            _ = inr == term
        assert snapshot(model) == before
        assert not foreign.usd.exchange


def test_tiny_quotes_and_overflowing_group_joins(model):
    usd, eur, inr, gbp = model.currencies
    usd.set_rate(eur, 1e-18)
    with pytest.raises(ValueError):
        usd.set_rate(eur, 2e-18)
    gbp.set_rate(inr, 1e300)
    before = snapshot(model)
    with pytest.raises(ValueError):
        inr.set_rate(eur, 1)
    assert snapshot(model) == before


def test_saved_model_keeps_rate_lookups(model):
    _ = model.eur == 0.8 * model.usd
    _ = model.inr == model.usd / 80
    restored = dill.loads(dill.dumps(model))
    assert restored.inr.exchange[restored.eur] == pytest.approx(0.015625)
    assert restored.eur.howmany(restored.inr) == pytest.approx(64)
    restored.gbp.set_rate(restored.inr, 100)
    assert not model.gbp.exchange


@pytest.mark.parametrize("divisor", [True, False, 0, -1, math.inf, math.nan])
def test_invalid_divisor_cannot_declare_parity(model, divisor):
    before = snapshot(model)
    with pytest.raises((TypeError, ValueError)):
        _ = model.usd == model.eur / divisor
    assert snapshot(model) == before


def test_cannot_transfer_registered_currency_to_another_model(model):
    model.eur.set_rate(model.usd, 0.8)
    other = Model()
    other.gbp = Currency()
    before = snapshot(model)
    with pytest.raises(ValueError, match="registered"):
        other.reassigned = model.eur
    assert model.eur.model is model and model.eur.name == "eur"
    assert other.currencies == [other.gbp]
    assert "reassigned" not in other.added
    with pytest.raises(ValueError):
        model.eur.set_rate(other.gbp, 2)
    assert snapshot(model) == before
