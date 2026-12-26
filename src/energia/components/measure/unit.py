"""Custom model units related by positive scale factors."""

from __future__ import annotations

from math import isfinite

from ..._core._name import _Name


def _positive(value: int | float) -> int | float:
    """Validate before deriving a scale or taking its reciprocal."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        message = "A unit scale must be a number"
        raise TypeError(message)
    if value <= 0 or not isfinite(value):
        message = "A unit scale must be positive and finite"
        raise ValueError(message)
    return value


class Unit(_Name):
    """
    Define a model-local unit relative to another unit.

    Independent roots remain unrelated even when their labels agree. A derived
    unit stores the root in ``basis`` and its magnitude in root units in ``times``.
    For example, for ``kg = 1000 * g``, ``g.howmany(kg)`` is 0.001.
    """

    def __init__(
        self,
        basis: Unit | None = None,
        times: int | float | None = None,
        label: str = "",
    ):
        """Define a root or scale a parent without changing its definition."""
        super().__init__(label)
        scale = 1 if times is None else _positive(times)
        if basis is None:
            if scale != 1:
                message = "A scale other than one requires a basis unit"
                raise ValueError(message)
            self.basis = None
            self.times = 1
        else:
            if not isinstance(basis, Unit):
                message = "The basis must be a Unit"
                raise TypeError(message)
            self.basis = basis.root
            self.times = _positive(basis.times * scale)

    @property
    def root(self) -> Unit:
        """Return the original model unit that anchors this scale."""
        return self if self.basis is None else self.basis

    def howmany(self, basis: Unit) -> float:
        """Return the number of target units equivalent to one source unit."""
        if not isinstance(basis, Unit):
            message = "The target must be a model unit"
            raise TypeError(message)
        if self.root is not basis.root:
            message = f"{self} and {basis} do not have a common basis for comparison"
            raise ValueError(message)
        return _positive(self.times / basis.times)

    def __truediv__(self, other: int | float | Unit) -> Unit | float:
        """Compare related units or derive a smaller one using a scalar divisor."""
        if isinstance(other, Unit):
            return self.howmany(other)
        return Unit(self, 1 / _positive(other), f"{self.label}/{other}")

    def __mul__(self, other: int | float) -> Unit:
        """Derive a unit containing the given number of source units."""
        return Unit(self, _positive(other), f"{self.label}.{other}")

    def __rmul__(self, other: int | float) -> Unit:
        """Allow the scalar on either side of the unit."""
        return self * other
