"""Miscellaneous Commodities."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .resource import Resource

if TYPE_CHECKING:
    from ..measure.unit import Unit


class Package(Resource):
    """
    Package, discrete.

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
        """Create a discrete packaging resource with an optional unit basis."""
        Resource.__init__(self, basis=basis, label=label, citations=citations, **kwargs)


class Human(Resource):
    """
    Human.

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
        """Create a human resource with an optional unit basis."""
        Resource.__init__(self, basis=basis, label=label, citations=citations, **kwargs)


class Mana(Resource):
    """
    Mana.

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
        """Create a mana resource with an optional unit basis."""
        Resource.__init__(self, basis=basis, label=label, citations=citations, **kwargs)


class Etc(Resource):
    """
    Etc, used for resources that do not fit into the other categories.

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
        """Create a miscellaneous resource with an optional unit basis."""
        Resource.__init__(self, basis=basis, label=label, citations=citations, **kwargs)
