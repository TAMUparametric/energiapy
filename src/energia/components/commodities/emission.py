"""Emission."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .commodity import Commodity

if TYPE_CHECKING:
    from ..measure.unit import Unit


class Emission(Commodity):
    """
    An emission associated with an operation.

    :param basis: Unit in which the commodity is measured.
    :type basis: Unit | None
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

    def __init__(
        self,
        basis: Unit | None = None,
        label: str = "",
        citations: str = "",
        **kwargs,
    ):
        """Create an emission measured in the optional basis unit."""
        Commodity.__init__(
            self,
            basis=basis,
            label=label,
            citations=citations,
            **kwargs,
        )
