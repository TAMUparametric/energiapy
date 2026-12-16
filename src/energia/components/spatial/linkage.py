"""Linkage links Locations through Transits."""

from __future__ import annotations

from functools import cached_property
from operator import is_
from typing import TYPE_CHECKING, Self, override

from gana import I

from ..._core._x import _X

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ...dimensions.space import Space
    from .location import Location


class Linkage(_X):
    """
    A directed link from one location to another.

    Assign the link to the model to name it. For example,
    ``m.rail = Linkage(source=m.mine, sink=m.port)`` names the route ``rail``.

    :param source: Location where the route starts.
    :type source: Location
    :param sink: Location where the route ends.
    :type sink: Location
    :param dist: Distance from source to sink.
    :type dist: float | None
    :param bi: Create a second link for the return trip when set to ``True``.
    :type bi: bool
    :param auto: Whether the model generated the link automatically.
    :type auto: bool
    :param label: Descriptive label for the route.
    :type label: str
    :param citations: Source of the route data.
    :type citations: str

    :ivar model: Model to which the Linkage belongs.
    :vartype model: Model
    :ivar space: Space to which the Linkage belongs.
    :vartype space: Space
    :ivar network: Network to which the Linkage belongs.
    :vartype network: Loc
    """

    @override
    def __init__(
        self,
        source: Location,
        sink: Location,
        dist: float | None = None,
        bi: bool = False,
        auto: bool = False,
        label: str = "",
        citations: str = "",
    ):
        """Connect the source and sink locations."""
        if is_(source, sink):
            # if the source and sink are the same, throw error
            message = f"source and sink can't both be {source}"
            raise ValueError(message)

        self.source = source
        self.sink = sink
        self.dist = dist
        self.bi = bi
        self.auto = auto

        _X.__init__(self, label=label, citations=citations)

        self.sib: Self | None = None

        self.hierarchy = 1

        # default multiplier
        self.multiplier = dist or 1.0

    @cached_property
    def space(self) -> Space:
        """Space to which the Location belongs."""
        return self.model.space

    @property
    def network(self) -> Location:
        """Network to which the Location belongs."""
        return self.model.network

    @property
    def isnetwork(self) -> bool:
        """
        Is this the network of the model?

        Linkage can never be the network
        """
        return False

    @property
    def isin(self) -> Location | None:
        """Return the containing location, registering this link only once."""
        parent = self.source.isin
        if parent is None or not is_(parent, self.sink.isin):
            parent = self.network
        # Parent contents drive spatial sums, so repeated reads must not
        # register the same route more than once.
        if not any(is_(member, self) for member in parent.has):
            parent.has += (self,)
        return parent

    @property
    def tree(self) -> dict:
        """Represent the linkage as a leaf in the spatial hierarchy."""
        return {}

    def all(self) -> Iterator[Location | Linkage]:
        """Return an empty iterator since a linkage has no descendants."""
        return iter(())

    def rev(self):
        """
        Reversed Link.

        .. admonition:: Example

            .. code-block:: python

                from energia import Linkage, Location, Model

                m = Model()
                m.mine, m.port = Location(), Location()
                m.rail = Linkage(source=m.mine, sink=m.port)
                assert m.rail.rev() is None
        """
        # locations are all uni directional
        # if bi is True, create another link for the other direction
        # and set self.bi to False
        if self.bi:
            self.bi = False
            return -self
        return None

    def __neg__(self):
        """
        Return the reverse route, creating and pairing it on first use.

        .. admonition:: Example

            .. code-block:: python

                from energia import Linkage, Location

                mine, port = Location(), Location()
                outbound = Linkage(mine, port, dist=18)
                inbound = -outbound
                assert inbound.source is port and inbound.sink is mine
                assert inbound.dist == 18
                assert -inbound is outbound
        """
        # creates a new Link in the opposite direction
        if self.sib is not None:
            return self.sib

        if self.label:
            label = self.label + "(-)"
            self.label = self.label + "(+)"
        else:
            label = None

        _link = Linkage(
            source=self.sink,
            sink=self.source,
            dist=self.dist,
            label=label,
        )
        if self.auto:
            _link.name = f"{self.sink.name}-{self.source.name}"
        else:
            _link.name = "-" + self.name
        _link.sib, self.sib = self, _link
        return _link

    def __eq__(self, other: int | float | Self) -> Self | bool:
        """Sets the distance of a linkage."""
        # sets the distance of a linkage
        # each linkage has a unique distance
        if isinstance(other, (int, float)):
            self.dist = other

            self.model = self.source.model

            if not self.name:
                self.name = rf"{self.source.name}_{self.sink.name}"

            setattr(self.model, self.name, self)

            return self

        if is_(self, other):
            return True
        return False

    @cached_property
    def I(self) -> I:  # noqa: E743, RUF100 -- public Gana index name; Codacy omits E743
        """Return the Gana index set for this component."""
        _index = I(self.name, tag=self.label or "")
        setattr(self.program, self.name, _index)
        return _index

    def update_hierarchy(self, hierarchy: int = 0):
        """Updates the hierarchy of the locations."""
        self.hierarchy = hierarchy
