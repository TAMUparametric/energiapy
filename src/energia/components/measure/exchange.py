"""Immutable exchange quotes for observed date and scenario pairs."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from types import MappingProxyType

from ..commodities.currency import Currency, _positive_rate

type _Key = tuple[date, str]
type _Quote = tuple[date, str, Currency, float]


def _check_key(on: date, scenario: str) -> None:
    if not isinstance(on, date) or isinstance(on, datetime):
        message = "Supply a calendar date, without a time"
        raise TypeError(message)
    if not isinstance(scenario, str) or not scenario.strip():
        message = "A scenario label must be a nonempty string"
        raise ValueError(message)


def _registered(currency: Currency) -> bool:
    """A model pointer alone does not establish registration."""
    return (
        isinstance(currency, Currency)
        and currency.model is not None
        and any(item is currency for item in currency.model.currencies)
    )


def _check_currencies(reference: Currency, currencies: tuple[Currency, ...]) -> None:
    if not _registered(reference):
        message = "Select a reference currency registered on a model"
        raise ValueError(message)
    seen = {reference}
    for currency in currencies:
        if not _registered(currency) or currency.model is not reference.model:
            message = "All currencies must belong to the reference model"
            raise ValueError(message)
        if currency in seen:
            message = "List each non-reference currency exactly once"
            raise ValueError(message)
        seen.add(currency)


def _ordered_keys(keys: Sequence[_Key]) -> tuple[_Key, ...]:
    pairs = tuple((on, scenario) for on, scenario in keys)
    for on, scenario in pairs:
        _check_key(on, scenario)
    if not pairs or len(set(pairs)) != len(pairs):
        message = "Supply one or more distinct date and scenario pairs"
        raise ValueError(message)
    return pairs


@dataclass(frozen=True, slots=True, init=False, eq=False)
class ExchangeRates:
    """
    A complete table of reference units per unit of each quoted currency.

    Each quote is a tuple of date, scenario, non-reference currency and rate.
    Only explicitly supplied date and scenario pairs are available. This table
    never writes to the model's currency rates or scenario.
    """

    reference: Currency
    currencies: tuple[Currency, ...]
    keys: tuple[_Key, ...]
    _rates: Mapping[tuple[date, str, Currency], float] = field(repr=False)

    def __init__(
        self,
        reference: Currency,
        currencies: Sequence[Currency],
        keys: Sequence[_Key],
        quotes: Iterable[_Quote],
    ) -> None:
        """Copy inputs and reject any incomplete or ambiguous observation."""
        ordered = tuple(currencies)
        _check_currencies(reference, ordered)
        pairs = _ordered_keys(keys)
        rates = {(on, scenario, reference): 1.0 for on, scenario in pairs}
        for on, scenario, currency, value in quotes:
            _check_key(on, scenario)
            if not isinstance(currency, Currency):
                message = "Each quote must identify a single currency"
                raise TypeError(message)
            key = (on, scenario, currency)
            if (on, scenario, reference) not in rates or currency not in ordered:
                message = f"Unexpected currency or observation for {on} and {scenario}"
                raise ValueError(message)
            if key in rates:
                message = f"Duplicate quote for {currency} on {on} in {scenario}"
                raise ValueError(message)
            rates[key] = _positive_rate(value)

        if len(rates) != (len(ordered) + 1) * len(pairs):
            message = "Each observation requires one quote per listed currency"
            raise ValueError(message)
        object.__setattr__(self, "reference", reference)
        object.__setattr__(self, "currencies", ordered)
        object.__setattr__(self, "keys", pairs)
        object.__setattr__(self, "_rates", MappingProxyType(rates))

    def factor(
        self,
        source: Currency,
        target: Currency,
        *,
        on: date,
        scenario: str,
    ) -> float:
        """Return target units per source unit at exactly this observation."""
        _check_key(on, scenario)
        if not isinstance(source, Currency) or not isinstance(target, Currency):
            message = "Select two currencies from the table"
            raise TypeError(message)
        try:
            numerator = self._rates[on, scenario, source]
            denominator = self._rates[on, scenario, target]
        except KeyError as error:
            message = f"No quote for {source} to {target} on {on} in {scenario}"
            raise ValueError(message) from error
        return _positive_rate(numerator / denominator)
