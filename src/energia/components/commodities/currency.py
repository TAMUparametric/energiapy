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
    if value <= 0 or not isfinite(value):
        message = "A currency quote must be positive and finite"
        raise ValueError(message)
    return float(value)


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

        # Members share a reference unit. A tuple avoids hashing partially
        # restored components while loading a serialized model.
        self._group: tuple[Currency, ...] = (self,)
        self._scale = 1.0

        if self.locs:
            for loc in self.locs:
                loc.currency = self
                for child in loc.alsohas:
                    child.currency = self

    @property
    def exchange(self) -> Mapping[Currency, float]:
        """Return read-only rates to the other currencies in this group."""
        return MappingProxyType(
            {other: self.howmany(other) for other in self._group if other is not self},
        )

    def howmany(self, cash: Currency) -> float:
        """Return target units bought by one unit of this currency."""
        if not isinstance(cash, Currency) or cash._group is not self._group:
            message = f"No exchange rate from {self} to {cash}"
            raise ValueError(message)
        return self._scale / cash._scale

    def set_rate(self, target: Currency, factor: float) -> None:
        """
        Declare that one unit of this currency buys ``factor`` target units.

        For example, ``model.eur.set_rate(model.usd, 0.8)`` is equivalent to
        ``model.eur == 0.8 * model.usd``. Use a factor of one for parity.
        Consistent declarations leave existing rates unchanged.
        """
        rate = _positive_rate(factor)
        if not isinstance(target, Currency):
            message = "Expected a single target currency"
            raise TypeError(message)
        if self.model is None or self.model is not target.model:
            message = "Currencies must belong to the same model"
            raise ValueError(message)
        if self._group is target._group:
            if not isclose(self.howmany(target), rate, rel_tol=1e-12, abs_tol=0):
                message = f"Conflicting rate from {self} to {target}"
                raise ValueError(message)
            return

        # Express the source group in the target reference. Check every
        # resulting ratio for representability before joining either group.
        multiplier = rate * target._scale / self._scale
        scales = [_positive_rate(c._scale * multiplier) for c in self._group]
        scales.extend(c._scale for c in target._group)
        _positive_rate(max(scales) / min(scales))
        group = self._group + target._group
        for currency, scale in zip(group, scales, strict=True):
            currency._scale = scale
            currency._group = group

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
