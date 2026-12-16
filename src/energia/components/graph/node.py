"""Node."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..._core._name import _Name

if TYPE_CHECKING:
    from ...represent.ations.graph import Graph


class Node(_Name):
    """
    Node of a graph.

    :param label: Text displayed when plotting the node.
    :type label: str

    :ivar graph: Graph associated with this node, initially ``None``.
    :vartype graph: Graph | None
    :ivar name: Name of the node, initially empty.
    :vartype name: str
    """

    def __init__(self, label: str = ""):
        """Create a labeled node awaiting assignment to a graph."""
        self.graph: Graph | None = None
        _Name.__init__(self, label=label)
