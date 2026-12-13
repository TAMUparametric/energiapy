"""Time Periods."""

from __future__ import annotations

import logging
from functools import cached_property
from itertools import groupby
from math import prod, ulp
from operator import is_
from typing import TYPE_CHECKING, Self

from gana import I as Idx

from ..._core._x import _X
from ...modeling.parameters.value import Value
from ...utils.dictionary import NotFoundError, compare
from .lag import Lag

if TYPE_CHECKING:
    from gana.sets.constraint import C

    from ...components.temporal.modes import Modes
    from ...dimensions.time import Time


logger = logging.getLogger("energia")


class Periods(_X):
    """
    A discretization of Time.

    :param periods: Number of periods in Periods. Defaults to 1.
    :type periods: int | float
    :param of: The periods of which this is a multiple. Defaults to None.
    :type of: Periods | Lag, optional
    :param name: Name of the periods. Defaults to None.
    :type name: str, optional
    :param label: Label of the periods. Defaults to None.
    :type label: str, optional
    :param weight: Number of original periods represented. Defaults to 1.
        This count is independent of period duration. Use ``Sample.weighted_sum()``
        to apply it explicitly to a total.
    :type weight: int | float, optional

    :ivar model: Model to which the Periods belongs.
    :vartype model: Model
    :ivar time: Time to which the Periods belongs.
    :vartype time: Time
    :ivar horizon: Horizon of the Time.
    :vartype horizon: Periods
    :ivar I: Index set of the Periods.
    :vartype I: I
    :ivar constraints: List of constraints associated with the Periods. Defaults to [].
    :vartype constraints: list[str]
    :ivar domains: List of domains associated with the Periods. Defaults to [].
    :vartype domains: list[Domain]
    :ivar aspects: Aspects associated with the Periods.
    :vartype aspects: dict[Aspect, list[Domain]]
    """

    def __init__(
        self,
        size: int | float = 1,
        of: Self | None = None,
        n: int | None = None,
        label: str = "",
        citations: str = "",
        weight: int | float = 1,
    ):
        """Define a period scale and register it with its basis when one is supplied."""
        self.size = size
        self.weight = weight

        if of is not None:
            of.isof.append(self)

        self.of = of

        # is a period of
        self.isof: list[Self] = []

        _X.__init__(self, label=label, citations=citations)

        # if this is a slice of another period
        self.slice: slice | None = None

        # if this is a single period in Periods
        self.n = n

        # if parent is true, this is part of another periods set
        self.parent: Self | None = None

        self.modes: list[Modes] = []

        if self.of is not None and self.size:
            # self.tree = {self.of: self.of.tree}
            self.name = f"{self.size}{self.of}"

        self._howmany: dict[Periods, float] = {}

    def isroot(self):
        """Is used to define another period?"""
        if self.of is None:
            return True
        return None

    def ishorizon(self) -> bool:
        """Is this the horizon of the model?"""
        return self == self.time.horizon

    @property
    def tree(self) -> dict[Self, dict]:
        """Tree representation of the Periods."""
        if self.of is None:
            return {self: {}}

        return {self: self.of.tree}

    @property
    def cons(self) -> list[C]:
        """Constraints."""
        return [getattr(self.program, c) for c in self.constraints]

    @property
    def horizon(self) -> Self:
        """Time Horizon."""
        return self.time.horizon

    @cached_property
    def time(self) -> Time:
        """Time to which the Periods belongs."""
        return self.model.time

    @property
    def coarser_periods(self) -> list[Self]:
        """Direct containing scales, whether declared by multiplication or division."""
        coarser = [period for period in self.isof if period.size >= 1]
        if self.of is not None and self.size < 1:
            coarser.insert(0, self.of)
        return coarser

    @property
    def _scale(self) -> Self:
        """Return the declared scale behind a positional selection."""
        return self if self.parent is None else self.parent._scale

    def _positions(self, size: int) -> range:
        """Apply Python indexing to the ordered periods across the whole horizon."""
        if self.parent is None:
            return range(size)
        positions = self.parent._positions(size)
        if self.slice is not None:
            return positions[self.slice]
        position = positions[self.n]
        return range(position, position + 1)

    @cached_property
    def _selected(self) -> range:
        """Validate the selection before registering any variables."""
        positions = self._positions(prod(map(len, self._scale.I)))
        if not positions:
            message = f"Cannot bind an empty period selection: {self}"
            raise ValueError(message)
        return positions

    def _blocks(self):
        """Split a flat selection at boundaries of the innermost time axis."""
        width = len(self._scale.I[-1])
        start = 0
        for _, members in groupby(self._selected, key=lambda pos: pos // width):
            stop = start + sum(1 for _ in members)
            yield slice(start, stop)
            start = stop

    def _selected_axes(self):
        """Project one block onto its containing time coordinates and local offsets."""
        axes = list(self._scale.I)
        positions = self._selected
        outer, first = divmod(positions[0], len(axes[-1]))
        end, last = divmod(positions[-1], len(axes[-1]))
        if outer != end:
            message = "A single variable view cannot span multiple containing periods"
            raise ValueError(message)
        stop = last + (1 if positions.step > 0 else -1)
        axes[-1] = axes[-1][first : None if stop < 0 else stop : positions.step]
        for i in range(len(axes) - 2, -1, -1):
            outer, member = divmod(outer, len(axes[i]))
            axes[i] = axes[i][member : member + 1]
        return tuple(axes)

    @cached_property
    def I(self) -> Idx:  # noqa: E743, RUF100 -- public Gana index
        """Return the time axes or a view of their existing members."""
        if self.parent is not None:
            return self._selected_axes()

        if coarser := self.coarser_periods:
            return (*coarser[0].I, self.i)
        return (self.i,)

    @cached_property
    def i(self) -> Idx:
        """Index the subdivisions within one containing period."""
        coarser = self.coarser_periods
        size = coarser[0].howmany(self) if coarser else 1
        if size != int(size):
            message = (
                f"{coarser[0]} contains a nonintegral number of {self} periods: {size}"
            )
            raise ValueError(message)
        _i = Idx(size=int(size), tag=self.label or "")
        setattr(self.program, self.name, _i)
        return _i

    @property
    def true_size(self) -> float:
        """True size of the Periods."""
        if self.of is None:
            return self.size

        return self.size * self.of.true_size

    def howmany(self, of: Periods):
        """Return the number of periods at the supplied scale per period at this scale."""
        # Cached result?
        if of in self._howmany:
            return self._howmany[of]

        attempts = [
            lambda: compare(self.tree, of),
            lambda: 1 / compare(of.tree, self),
            lambda: self.size / compare(of.tree, self.of),
            lambda: compare(self.tree, of.of) / of.size,
        ]

        for attempt in attempts:
            try:
                result = attempt()
            except NotFoundError:
                continue
            # Taking the reciprocal of a subdivision can miss an integer by roundoff.
            nearest = round(result)
            if abs(result - nearest) <= ulp(result):
                result = nearest
            self._howmany[of] = result
            return result

        message = f"No common basis between {self} and {of}"
        raise ValueError(message)

    def __mul__(self, times: int | float):
        """Create a scaled period, a lag for a negative factor, or zero for a zero factor."""
        if times == 0:
            return 0

        if times < 0:
            # if multiplying by a negative number
            # return a lag
            # if not self._of:
            return Lag(of=self, periods=-times)

            # raise ValueError(f"{self} is not a period of anything, so cannot be lagged")

        # if times < 1:
        #     return (1 / times) * self

        return Periods(size=times, of=self)

    def __truediv__(self, other: int | float):
        """
        Compare two period scales or subdivide this scale by a numeric factor.

        .. admonition:: Example

            .. code-block:: python

                from energia import Model, Periods

                m = Model()
                m.shift = Periods()
                m.hour = m.shift / 8
                assert m.shift / m.hour == 8
        """
        if isinstance(other, Periods):
            return self.howmany(other)

        return self * (1 / other)

        # return Periods(periods=other, of=self)

    def __rtruediv__(self, other: int | float):
        """Attach a numeric value to this period as a rate."""
        return Value(value=other, periods=self)

    def __rmul__(self, other: int | float):
        """Apply a scale factor to the period with the number on the left."""
        return self * other

    # def __call__(self, times):
    #     return Periods(size=times, of=self)

    def __neg__(self):
        """
        Return a lag of one period at this scale.

        .. admonition:: Example

            .. code-block:: python

                from energia import Model, Periods

                m = Model()
                m.hour = Periods()
                previous_hour = -m.hour
                assert previous_hour.of is m.hour
                assert previous_hour.periods == 1
        """
        return self * -1

    def __len__(self):
        """Return the integer ratio computed by comparing this scale to the model horizon."""
        return int(self.howmany(self.time.horizon))

    def __eq__(self, other: Self | Lag):
        """Test whether both operands refer to the same period object."""
        return is_(self, other)

    def __ge__(self, other: Self):
        """Test whether this period is longer than or equal in duration to the other."""
        if isinstance(other, Periods):
            return self.time.horizon.howmany(self) <= self.time.horizon.howmany(other)
        raise NotImplementedError

    def __gt__(self, other: Self):
        """Test whether this period is longer than the other on their common horizon."""
        if isinstance(other, Periods):
            return self.time.horizon.howmany(self) < self.time.horizon.howmany(other)
        raise NotImplementedError

    def __le__(self, other: Self):
        """Test whether this period is shorter than or equal in duration to the other."""
        if isinstance(other, Periods):
            return self.time.horizon.howmany(self) >= self.time.horizon.howmany(other)
        raise NotImplementedError

    def __lt__(self, other: Self):
        """Test whether this period is shorter than the other on their common horizon."""
        if isinstance(other, Periods):
            return self.time.horizon.howmany(self) > self.time.horizon.howmany(other)
        raise NotImplementedError

    def __getitem__(self, key: int | slice):
        """
        Select periods in chronological order across the horizon.

        For example, ``m.thermal.operate(m.hours[0]) == 1`` binds the first
        modeled hour. Negative indices count back from the end of the horizon.
        """
        periods = Periods()
        periods.parent = self
        periods.of = self.of
        periods.model = self.model
        periods.weight = self.weight

        if isinstance(key, slice):
            periods.slice = key
            start = "" if key.start is None else key.start
            stop = "" if key.stop is None else key.stop
            step = "" if key.step is None else f":{key.step}"
            periods.name = f"{self}[{start}:{stop}{step}]"
        else:
            # single period
            periods.n = key
            periods.name = rf"{self}[{key}]"

        return periods
