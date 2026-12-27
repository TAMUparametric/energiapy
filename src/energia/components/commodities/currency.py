"""Currency."""

from __future__ import annotations

from collections.abc import Mapping
from math import isclose, isfinite
from numbers import Real
from types import MappingProxyType
from typing import TYPE_CHECKING

from ...modeling.parameters.conversion import Conversion
from .commodity import Commodity

if TYPE_CHECKING:
    from ...components.spatial.location import Location


def _positive_rate(value: float) -> float:
    """Validate a scalar quote before changing any currency state."""
    if isinstance(value, bool) or not isinstance(value, Real):
        message = "A currency quote must be a real number"
        raise TypeError(message)
    try:
        rate = float(value)
    except OverflowError as error:
        message = "The currency quote is outside the representable range"
        raise ValueError(message) from error
    if rate <= 0 or not isfinite(rate):
        message = "A currency quote must be positive and finite"
        raise ValueError(message)
    return rate


class Currency(Commodity):
    """
    A currency for spending and revenue at the supplied locations.

    :param locs: Locations that use this currency.
    :type locs: Location
    :param label: Descriptive label used in plots.
    :type label: str
    :param citations: Source of the commodity data.
    :type citations: str
    :param kwargs: Modeling attributes applied when the model registers the commodity.

    :ivar model: The model to which the component belongs.
    :vartype model: Model
    :ivar name: Set when the component is assigned as a Model attribute.
    :vartype name: str
    :ivar constraints: Names of constraints associated with the component.
    :vartype constraints: set[str]
    :ivar domains: List of domains associated with the component.
    :vartype domains: list[Domain]
    :ivar aspects: Aspects associated with the component with domains.
    :vartype aspects: dict[Aspect, set[Domain]]
    :ivar conversions: List of conversions associated with the commodity. Defaults to [].
    :vartype conversions: list[Conversion]
    :ivar insitu: Whether the commodity is produced and consumed in place.
    :vartype insitu: bool
    """

    locs: list[Location] | None = None

    def __init__(
        self,
        *locs: Location,
        label: str = "",
        citations: str = "",
        **kwargs,
    ):
        """Assign this currency to the supplied locations and their recorded descendants."""
        self.locs = list(locs)
        Commodity.__init__(self, label=label, citations=citations, **kwargs)

        if self.locs:
            for loc in self.locs:
                loc.currency = self
                for child in loc.alsohas:
                    child.currency = self

    @property
    def exchange(self) -> Mapping[Currency, float]:
        """Return read-only rates to the other currencies in this group."""
        if self.model is None:
            return MappingProxyType({})
        return self.model.system.currency_rates.exchange(self)

    def howmany(self, cash: Currency) -> float:
        """Return target units bought by one unit of this currency."""
        if self is cash:
            return 1.0
        if self.model is None:
            message = "Register the currency before looking up a rate"
            raise ValueError(message)
        return self.model.system.currency_rates.factor(self, cash)

    def set_rate(self, target: Currency, factor: float) -> None:
        """
        Declare that one unit of this currency buys ``factor`` target units.

        For example, ``model.eur.set_rate(model.usd, 0.8)`` is equivalent to
        ``model.eur == 0.8 * model.usd``. Use a factor of one for parity.
        Consistent declarations leave existing rates unchanged.
        """
        if self.model is None:
            message = "Register the currency before declaring a rate"
            raise ValueError(message)
        self.model.system.currency_rates.set_rate(self, target, factor)

    def __truediv__(self, other: int | float) -> Conversion:
        """Validate the quote divisor before it becomes a reciprocal rate."""
        return super().__truediv__(_positive_rate(other))

    def __eq__(self, other: object) -> bool:
        """Compare by identity, or declare a rate from a single currency term."""
        if isinstance(other, Conversion):
            if len(other.balance) != 1:
                message = "A rate declaration requires exactly one currency term"
                raise ValueError(message)
            target, factor = next(iter(other.balance.items()))
            self.set_rate(target, factor)
            return True
        return self is other


class _StaticRates:
    """Keep connected currencies on one reference scale per model system."""

    def __init__(self, currencies: list[Currency]) -> None:
        """Track registrations by identity and index groups by unique model name."""
        self._currencies = currencies
        self._groups: dict[str, dict[str, float]] = {}

    def _group(self, currency: Currency) -> dict[str, float]:
        if not isinstance(currency, Currency):
            message = "Expected a single currency"
            raise TypeError(message)
        if not any(item is currency for item in self._currencies):
            message = "Currencies must be registered on the same model"
            raise ValueError(message)
        return self._groups.get(currency.name, {currency.name: 1.0})

    def exchange(self, source: Currency) -> Mapping[Currency, float]:
        """Compute a read-only snapshot excluding the identity quote."""
        group = self._group(source)
        return MappingProxyType(
            {
                other: group[source.name] / group[other.name]
                for other in self._currencies
                if other is not source and other.name in group
            },
        )

    def factor(self, source: Currency, target: Currency) -> float:
        """Resolve a quote only when both currencies share a reference."""
        group = self._group(source)
        self._group(target)
        if target.name not in group:
            message = f"No exchange rate from {source} to {target}"
            raise ValueError(message)
        return group[source.name] / group[target.name]

    def set_rate(self, source: Currency, target: Currency, factor: float) -> None:
        """Join two groups only after checking all resulting scales."""
        rate = _positive_rate(factor)
        left, right = self._group(source), self._group(target)
        if target.name in left:
            current = left[source.name] / left[target.name]
            if not isclose(current, rate, rel_tol=1e-12, abs_tol=0):
                message = f"Conflicting rate from {source} to {target}"
                raise ValueError(message)
            return

        # Express the source group in the target reference. Validate the
        # extreme ratio before making the new group visible to any member.
        multiplier = rate * right[target.name] / left[source.name]
        group = {
            name: _positive_rate(scale * multiplier) for name, scale in left.items()
        }
        group.update(right)
        _positive_rate(max(group.values()) / min(group.values()))
        self._groups.update(dict.fromkeys(group, group))
