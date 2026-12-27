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
    # Offset and logarithmic units do not map zero to the base-unit origin.
    if any(
        registry.Quantity(0.0, unit).to_base_units().magnitude != 0
        for unit in (source, target)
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
    result = float(numerator) / factor(source, target)
    if not isfinite(result) or (result == 0 and numerator != 0):
        message = "The requested rate factor is outside the representable range"
        raise ValueError(message)
    return result


def convert(
    value: float | np.ndarray | xr.DataArray,
    source: pint.Unit | Unit,
    target: pint.Unit | Unit,
) -> float | np.ndarray | xr.DataArray:
    """
    Convert finite magnitudes and retain coordinates on labeled arrays.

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
    magnitude = _magnitude(value)
    if isinstance(source, Unit) and isinstance(target, Unit):
        result = magnitude * factor(source, target)
    else:
        _check_units(source, target)
        result = _physical(magnitude, source, target)
    output = np.asarray(result) if isinstance(value, np.ndarray) else float(result)
    if not np.isfinite(output).all():
        message = "Conversion produced a nonfinite value"
        raise ValueError(message)
    return output


def _magnitude(value: float | np.ndarray) -> np.ndarray:
    """Reject missing values and avoid rounding to zero at input precision."""
    if (
        not isinstance(value, (Real, np.ndarray))
        or np.asarray(value).dtype.kind not in "iuf"
    ):
        message = "Expected a real magnitude or a numeric array without units"
        raise TypeError(message)
    if np.ma.is_masked(value):
        message = "Resolve masked observations before converting"
        raise ValueError(message)
    if not np.isfinite(value).all():
        message = "All input values must be finite"
        raise ValueError(message)
    data = np.asarray(value)
    return data.astype(np.promote_types(data.dtype, np.float64), copy=False)
