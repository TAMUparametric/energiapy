"""Dated observations must be complete and must never fall back to static rates."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from itertools import product
from threading import Barrier

import pytest

from energia import Currency, ExchangeRates, Model
from energia.units import MWh, kWh, per_unit_factor

DAY = date(2026, 1, 1)
NEXT = date(2026, 1, 2)
ROWS = [
    (DAY, "base", 0.80, 0.0125, 64, 100, 0.040),
    (DAY, "high", 0.90, 0.0125, 72, 110, 0.045),
    (NEXT, "base", 0.84, 0.0120, 70, 104, 0.042),
]


@pytest.fixture
def data():
    m = Model()
    m.usd, m.eur, m.inr = Currency(), Currency(), Currency()
    m.eur.set_rate(m.usd, 0.7)
    keys = [row[:2] for row in ROWS]
    currencies = [m.eur, m.inr]
    quotes = [
        (on, label, currency, value)
        for on, label, eur, inr, *_ in ROWS
        for currency, value in zip(currencies, [eur, inr])
    ]
    return m, currencies, keys, quotes


def test_joint_quotes_reciprocals_and_original_line_items(data):
    m, currencies, keys, quotes = data
    rates = ExchangeRates(m.usd, currencies, keys, reversed(quotes))
    currencies.clear()
    keys.reverse()
    quotes.clear()
    assert rates.reference is m.usd
    assert rates.keys == tuple(row[:2] for row in ROWS)
    assert rates.currencies == (m.eur, m.inr)
    with pytest.raises(AttributeError):
        rates.reference = m.inr
    for day, label, eur, inr, cross, total, price in ROWS:

        def fx(a, b):
            return rates.factor(a, b, on=day, scenario=label)

        assert fx(m.eur, m.usd) == pytest.approx(eur)
        assert fx(m.inr, m.usd) == pytest.approx(inr)
        assert fx(m.eur, m.inr) == pytest.approx(cross)
        items = [(100, m.eur), (20, m.usd)]
        converted = [amount * fx(unit, m.usd) for amount, unit in items]
        assert sum(converted) == pytest.approx(total)
        assert [
            value * fx(m.usd, unit) for value, (_, unit) in zip(converted, items)
        ] == pytest.approx([100, 20])
        assert 50 * per_unit_factor(
            MWh, kWh, numerator=fx(m.eur, m.usd)
        ) == pytest.approx(price)
        for a, b, c in product(m.currencies, repeat=3):
            assert fx(a, b) * fx(b, a) == pytest.approx(1)
            assert fx(a, b) * fx(b, c) == pytest.approx(fx(a, c))
    assert m.eur.howmany(m.usd) == 0.7
    assert not m.inr.exchange


def test_missing_extra_and_mismatched_keys(data):
    m, cs, keys, qs = data
    other = Model()
    other.eur = Currency()
    for currencies, observations, quotes in [
        (cs, keys, qs[1:]),
        (cs, keys, [*qs, qs[0]]),
        (cs, keys, [*qs, (DAY, "extra", m.eur, 1)]),
        (cs, keys, [*qs, (DAY, "base", m.usd, 1)]),
        (cs, keys, [(DAY, "base", other.eur, 1), *qs[1:]]),
        (cs, keys + [keys[0]], qs),
        (cs, [(DAY, " ")], [(DAY, " ", m.eur, 1), (DAY, " ", m.inr, 2)]),
        (cs, [("2026-01-01", "base")], qs),
        ([*cs, m.usd], keys, qs),
        ([*cs, cs[0]], keys, qs),
        ([other.eur, m.inr], keys, qs),
        (cs, [], []),
    ]:
        with pytest.raises((TypeError, ValueError)):
            ExchangeRates(m.usd, currencies, observations, quotes)
    rates = ExchangeRates(m.usd, cs, keys, qs)
    for a, b, on, scenario in [
        (m.eur, m.usd, NEXT, "high"),
        (m.usd, m.usd, DAY, "unknown"),
        (m.eur, other.eur, DAY, "base"),
    ]:
        with pytest.raises(ValueError):
            rates.factor(a, b, on=on, scenario=scenario)


@pytest.mark.parametrize("bad", [0, -1, True, float("nan"), float("inf"), [1]])
def test_invalid_observation_rejected_before_modeling(data, bad):
    m, cs, keys, qs = data
    qs[-1] = (*qs[-1][:3], bad)
    with pytest.raises((TypeError, ValueError)):
        ExchangeRates(m.usd, cs, keys, qs)
    assert not m.program.variable_sets
    assert not m.program.constraint_sets
    assert not m.inr.exchange


def test_overlapping_scenarios_remain_local_after_bad_lookups(data):
    m, cs, keys, qs = data
    barrier = Barrier(2, timeout=15)

    def request(value):
        rates = ExchangeRates(m.usd, [m.eur], [keys[0]], [(DAY, "base", m.eur, value)])
        barrier.wait()
        with pytest.raises(ValueError):
            rates.factor(m.eur, m.usd, on=NEXT, scenario="base")
        barrier.wait()
        return rates.factor(m.eur, m.usd, on=DAY, scenario="base")

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(request, [0.80, 0.90])) == [0.80, 0.90]
    assert m.eur.howmany(m.usd) == 0.7


def test_invalid_currency_term_cannot_declare_a_static_quote(data):
    model, currencies, keys, quotes = data
    term = 2 * model.usd
    quotes[0] = (DAY, "base", term, 0.80)
    with pytest.raises(TypeError):
        ExchangeRates(model.usd, currencies, keys, quotes)
    assert model.eur.howmany(model.usd) == 0.7
    assert not model.inr.exchange
