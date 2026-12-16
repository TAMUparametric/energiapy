"""Edge."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..._core._name import _Name

if TYPE_CHECKING:
    from ...represent.ations.graph import Graph


class Edge(_Name):
    """
    Edge of a graph.

    :param label: Text displayed when plotting the edge.
    :type label: str

    :ivar graph: Graph associated with this edge, initially ``None``.
    :vartype graph: Graph | None
    :ivar name: Name of the edge, initially empty.
    :vartype name: str
    """

    def __init__(self, label: str = ""):
        """Create a labeled edge awaiting assignment to a graph."""
        self.graph: Graph | None = None
        _Name.__init__(self, label=label)
