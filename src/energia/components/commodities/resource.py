"""
Resources can participate in the following operations.

1. converted by Processes
2. stored by Storage
3. transported by Transits
4. lost by Storage and Transits
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from energia.components.commodities.commodity import Commodity

if TYPE_CHECKING:
    from ..measure.unit import Unit


class Resource(Commodity):
    """
    A resource such as water, hydrogen or electricity.

    Assign the resource to a model to name it. For example,
    ``m.water = Resource(label="Cooling water")`` uses ``water`` as its name.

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

    .. admonition:: Example

        .. code-block:: python

            from energia import Model, Resource, Unit

            m = Model()
            m.kg = Unit(label="kg")
            m.water = Resource(basis=m.kg)
            assert m.water.basis is m.kg
    """

    def __init__(
        self,
        basis: Unit | None = None,
        label: str = "",
        citations: str = "",
        **kwargs,
    ):
        """Create a resource with no associated inventory until it is linked to storage."""
        Commodity.__init__(
            self,
            basis=basis,
            label=label,
            citations=citations,
            **kwargs,
        )

        # base resource, if any in conversion
        self.inv_of: Resource | None = None

    def __init_subclass__(cls):
        """Preserve the resource representation and hashing behavior on subclasses."""
        # the hashing will be inherited by the subclasses
        cls.__repr__ = Resource.__repr__
        cls.__hash__ = Resource.__hash__
