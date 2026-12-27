"""Check model inputs before any variables or constraints are registered."""

import sys

from ...components.measure.unit import Unit


def reject_units(value: object) -> None:
    """Require bare coefficients, including in profiles, intervals and mode bounds."""
    if isinstance(value, (float, int)):
        return
    if isinstance(value, dict):
        for key, item in value.items():
            reject_units(key)
            reject_units(item)
        return
    if isinstance(value, (list, tuple)):
        for item in value:
            reject_units(item)
        return

    # A Pint object can only be present if its package is already loaded.
    pint = sys.modules.get("pint")
    if isinstance(value, Unit) or (
        pint is not None and isinstance(value, (pint.Unit, pint.Quantity))
    ):
        message = "Resolve units with convert() or factor() before modeling"
        raise TypeError(message)
