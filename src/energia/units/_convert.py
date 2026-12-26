"""Numerical conversions at the boundary of an Energia model."""

from __future__ import annotations

from math import isfinite
from numbers import Real

import numpy as np
import pint

from ..components.measure.unit import Unit
from ._registry import registry

try:
    import xarray as xr
except ModuleNotFoundError:
    xr = None


def _check_units(source, target) -> None:
    if not all(isinstance(unit, registry.Unit) for unit in (source, target)):
        message = "Use two physical units from energia.units or two related model units"
        raise TypeError(message)


def _physical(value, source, target):
    try:
        return registry.Quantity(value, source).to(target).magnitude
    except pint.DimensionalityError as error:
        message = (
            f"Cannot convert {source} to {target} without an explicit physical relation"
        )
        raise ValueError(message) from error


def factor(source: pint.Unit | Unit, target: pint.Unit | Unit) -> float:
    """Return target units per source unit for a multiplicative conversion."""
    if isinstance(source, Unit) and isinstance(target, Unit):
        return source.howmany(target)
    _check_units(source, target)
    if not all(
        registry.Quantity(1, unit)._is_multiplicative for unit in (source, target)
    ):
        message = "Absolute offset units require convert() with a value"
        raise ValueError(message)
    return float(_physical(1.0, source, target))


def per_unit_factor(
    source: pint.Unit | Unit,
    target: pint.Unit | Unit,
    *,
    numerator: float = 1.0,
) -> float:
    """Scale a rate per source into a rate per target, including its numerator."""
    if (
        isinstance(numerator, bool)
        or not isinstance(numerator, Real)
        or not isfinite(numerator)
    ):
        message = "A numerator factor must be a finite real number"
        raise ValueError(message)
    return float(numerator) / factor(source, target)


def convert(
    value: float | np.ndarray | xr.DataArray,
    source: pint.Unit | Unit,
    target: pint.Unit | Unit,
) -> float | np.ndarray | xr.DataArray:
    """Convert finite magnitudes and retain coordinates on labeled arrays.

    Supply bare magnitudes. Align distinct series with an exact join before
    arithmetic. Offsets are applied to absolute temperatures only.
    """
    if xr is not None and isinstance(value, xr.DataArray):
        if any(not index.is_unique for index in value.indexes.values()):
            message = "Labeled conversions require unique coordinates"
            raise ValueError(message)
        if "units" in value.attrs:
            message = "Supply bare magnitudes without conflicting units metadata"
            raise ValueError(message)
        return value.copy(data=_convert(value.data, source, target))
    return _convert(value, source, target)


def _convert(
    value: float | np.ndarray,
    source: pint.Unit | Unit,
    target: pint.Unit | Unit,
) -> float | np.ndarray:
    """Convert a finite magnitude or array, including absolute temperatures."""
    if (
        not isinstance(value, (Real, np.ndarray))
        or np.asarray(value).dtype.kind not in "iuf"
    ):
        message = "Expected a real magnitude or a numeric array without units"
        raise TypeError(message)
    if not np.isfinite(value).all():
        message = "All input values must be finite"
        raise ValueError(message)
    if isinstance(source, Unit) and isinstance(target, Unit):
        result = value * factor(source, target)
    else:
        _check_units(source, target)
        result = _physical(value, source, target)
    if not np.isfinite(result).all():
        message = "Conversion produced a nonfinite value"
        raise ValueError(message)
    return np.asarray(result) if isinstance(value, np.ndarray) else float(result)
