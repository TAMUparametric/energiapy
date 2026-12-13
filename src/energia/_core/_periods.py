"""Resolve positional selections against the declared time axes."""

from __future__ import annotations

from itertools import groupby
from math import prod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

    from gana import I as Idx

    from ..components.temporal.periods import Periods
    from ..modeling.indices.sample import Sample


def declared_scale(periods: Periods) -> Periods:
    """Find the time scale behind an integer or a nested slice."""
    while periods.parent is not None:
        periods = periods.parent
    return periods


def period_positions(periods: Periods | None, size: int) -> range:
    """Apply Python indexing to periods in chronological order over the horizon."""
    if periods is None or periods.parent is None:
        return range(size)
    positions = period_positions(periods.parent, size)
    if periods.slice is not None:
        return positions[periods.slice]
    position = positions[periods.n]
    return range(position, position + 1)


def selected_positions(periods: Periods) -> range:
    """Validate the selection before registering any variables."""
    size = prod(map(len, declared_scale(periods).I))
    positions = period_positions(periods, size)
    if not positions:
        message = f"Cannot bind an empty period selection: {periods}"
        raise ValueError(message)
    return positions


def period_blocks(sample: Sample) -> Iterator[tuple[slice, Sample]]:
    """Keep each Gana view within one containing period, preserving input order."""
    _ = sample.space
    periods = sample.domain.periods
    positions = selected_positions(periods)
    width = len(declared_scale(periods).I[-1])
    start = 0
    for _, members in groupby(positions, key=lambda pos: pos // width):
        stop = start + sum(1 for _ in members)
        block = slice(start, stop)
        if stop - start == len(positions):
            yield block, sample
        else:
            domain = sample.domain.edit({"periods": periods[block]})
            yield block, sample.aspect(domain=domain, report=sample.report)
        start = stop


def selected_axes(periods: Periods) -> tuple[Idx, ...]:
    """Project a block onto its containing time coordinates and local offsets."""
    axes = list(declared_scale(periods).I)
    positions = selected_positions(periods)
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
